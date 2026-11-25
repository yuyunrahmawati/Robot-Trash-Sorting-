"""
Low-Level PID Controller untuk Robot Trash Sorting
Aktuator : Motor DC Planetary Gear PG45 + Rotary Encoder
Driver   : Dual H-Bridge BTS7960 (43A)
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
    """Pengendali PID diskrit untuk kecepatan/posisi motor PG45 (Tuned untuk konveyor pemilah)."""

    def __init__(
        self,
        kp: float = 1.45,
        ki: float = 0.60,
        kd: float = 0.08,
        out_min: float = -255.0,
        out_max: float = 255.0,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.out_min = out_min
        self.out_max = out_max
        self.integral = 0.0
        self.prev_error = 0.0

    def reset(self) -> None:
        self.integral = 0.0
        self.prev_error = 0.0

    def update(self, setpoint: float, measurement: float, dt: float) -> float:
        if dt <= 0.0:
            raise ValueError("dt harus lebih besar dari 0")

        error = setpoint - measurement
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        self.prev_error = error

        output = (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        return max(self.out_min, min(self.out_max, output))
