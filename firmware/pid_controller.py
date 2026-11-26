"""
Low-Level PID Controller untuk Robot Trash Sorting
Aktuator : Motor DC Planetary Gear PG45 + Rotary Encoder
Driver   : Dual H-Bridge BTS7960 (43A)
Fitur    : Integrator Anti-Windup (Clamping & Back-Calculation)
"""

from dataclasses import dataclass


@dataclass
class PG45Encoder:
    """Konversi pulsa rotary encoder PG45 ke kecepatan putar (RPM) dan sudut (derajat)."""
    ppr_motor: float = 7.0
    gear_ratio: float = 19.2
    quadrature_factor: int = 4

    @property
    def counts_per_revolution(self) -> float:
        return self.ppr_motor * self.gear_ratio * self.quadrature_factor

    def ticks_to_rpm(self, delta_ticks: int, dt: float) -> float:
        if dt <= 0.0:
            raise ValueError("dt harus lebih besar dari 0")
        revolutions = delta_ticks / self.counts_per_revolution
        return (revolutions / dt) * 60.0

    def ticks_to_degrees(self, total_ticks: int) -> float:
        return (total_ticks / self.counts_per_revolution) * 360.0


@dataclass
class BTS7960Command:
    """Sinyal keluaran untuk motor driver BTS7960 (RPWM, LPWM, R_EN, L_EN)."""
    rpwm: int
    lpwm: int
    r_en: bool
    l_en: bool


class BTS7960Driver:
    """Pemetaan nilai sinyal kendali (-255..255) ke pin RPWM/LPWM driver BTS7960."""

    def __init__(self, max_pwm: int = 255, deadband: int = 8) -> None:
        self.max_pwm = max_pwm
        self.deadband = deadband
        self.enabled = True

    def emergency_stop(self) -> BTS7960Command:
        self.enabled = False
        return BTS7960Command(rpwm=0, lpwm=0, r_en=False, l_en=False)

    def compute_pwm_channels(self, control_signal: float) -> BTS7960Command:
        if not self.enabled:
            return BTS7960Command(rpwm=0, lpwm=0, r_en=False, l_en=False)

        clamped = max(-float(self.max_pwm), min(float(self.max_pwm), control_signal))
        pwm_val = int(round(abs(clamped)))

        if pwm_val < self.deadband:
            return BTS7960Command(rpwm=0, lpwm=0, r_en=True, l_en=True)

        if clamped > 0:
            return BTS7960Command(rpwm=pwm_val, lpwm=0, r_en=True, l_en=True)
        return BTS7960Command(rpwm=0, lpwm=pwm_val, r_en=True, l_en=True)


class PIDController:
    """Pengendali PID diskrit dengan Integrator Anti-Windup untuk motor PG45 & driver BTS7960."""

    def __init__(
        self,
        kp: float = 1.45,
        ki: float = 0.60,
        kd: float = 0.08,
        out_min: float = -255.0,
        out_max: float = 255.0,
        integral_limit: float = 180.0,
        enable_anti_windup: bool = True,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.out_min = out_min
        self.out_max = out_max
        self.integral_limit = abs(integral_limit)
        self.enable_anti_windup = enable_anti_windup
        self.integral = 0.0
        self.prev_error = 0.0

    def reset(self) -> None:
        self.integral = 0.0
        self.prev_error = 0.0

    def update(self, setpoint: float, measurement: float, dt: float) -> float:
        if dt <= 0.0:
            raise ValueError("dt harus lebih besar dari 0")

        error = setpoint - measurement
        candidate_integral = self.integral + (error * dt)

        if self.enable_anti_windup:
            # 1. Clamping batas maksimum akumulator integral
            candidate_integral = max(
                -self.integral_limit, min(self.integral_limit, candidate_integral)
            )

        derivative = (error - self.prev_error) / dt
        unclamped_output = (
            (self.kp * error) + (self.ki * candidate_integral) + (self.kd * derivative)
        )

        # 2. Conditional integration saat output PWM BTS7960 mengalami saturasi
        if self.enable_anti_windup:
            saturated_high = unclamped_output > self.out_max and error > 0
            saturated_low = unclamped_output < self.out_min and error < 0
            if not (saturated_high or saturated_low):
                self.integral = candidate_integral
        else:
            self.integral = candidate_integral

        self.prev_error = error
        final_output = (
            (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        )
        return max(self.out_min, min(self.out_max, final_output))


if __name__ == "__main__":
    encoder = PG45Encoder()
    driver = BTS7960Driver()
    pid = PIDController()

    target_rpm = 120.0
    measured_ticks = 90  # simulasi pembacaan encoder dalam dt = 0.02 s
    dt = 0.02

    current_rpm = encoder.ticks_to_rpm(measured_ticks, dt)
    control_pwm = pid.update(target_rpm, current_rpm, dt)
    cmd = driver.compute_pwm_channels(control_pwm)
    print(
        f"[Robot Trash Sorting] Target={target_rpm:.1f} RPM | "
        f"PG45={current_rpm:.1f} RPM | PWM={control_pwm:.1f} | "
        f"BTS7960(RPWM={cmd.rpwm}, LPWM={cmd.lpwm})"
    )
