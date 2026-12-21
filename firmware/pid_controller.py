"""
Low-Level PID Controller untuk Mobile Base Patroli — Robot Trash Sorting
Controller : ESP32-S3
Aktuator   : 3x Motor DC Planetary Gear PG45 + Rotary Encoder (Roda Patroli 1-3)
Driver     : 3x Dual H-Bridge BTS7960 (24V Power, 5V Logic)
Sensor IMU : BNO055 (I2C: SDA=IO18, SCL=IO46)
Fitur      : Integrator Anti-Windup (Clamping & Conditional Integration) + Hardware/Software E-Stop
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple


# Pemetaan pinout aktual ESP32-S3 sesuai Blok Diagram Sistem
ESP32_S3_PINOUT: Dict[str, Dict[str, int]] = {
    "imu_bno055": {"sda": 18, "scl": 46},
    "encoder_1": {"a": 12, "b": 13},
    "encoder_2": {"a": 14, "b": 15},
    "encoder_3": {"a": 3, "b": 21},
    "bts7960_1": {"rpwm": 4, "lpwm": 5},
    "bts7960_2": {"rpwm": 7, "lpwm": 6},
    "bts7960_3": {"rpwm": 11, "lpwm": 10},
}


@dataclass
class PG45Encoder:
    """Konversi pulsa quadrature rotary encoder PG45 ke kecepatan putar (RPM) dan sudut (derajat)."""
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
    """Pemetaan sinyal kendali (-255..255) ke kanal RPWM/LPWM driver BTS7960 (24V Power, 5V Logic)."""

    def __init__(self, max_pwm: int = 255, deadband: int = 8) -> None:
        self.max_pwm = max_pwm
        self.deadband = deadband
        self.enabled = True

    def emergency_stop(self) -> BTS7960Command:
        """Mematikan driver (sinkron dengan Emergency Button pemutus 24V)."""
        self.enabled = False
        return BTS7960Command(rpwm=0, lpwm=0, r_en=False, l_en=False)

    def reset_enable(self) -> None:
        self.enabled = True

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
    """Pengendali PID diskrit dengan Integrator Anti-Windup untuk setiap roda PG45 + BTS7960."""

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


class MobileBaseController:
    """Koordinator kendali 3 roda penggerak PG45 + BTS7960 & heading IMU BNO055 pada ESP32-S3."""

    def __init__(self, kp: float = 1.45, ki: float = 0.60, kd: float = 0.08) -> None:
        self.encoders: List[PG45Encoder] = [PG45Encoder() for _ in range(3)]
        self.drivers: List[BTS7960Driver] = [BTS7960Driver() for _ in range(3)]
        self.pids: List[PIDController] = [
            PIDController(kp=kp, ki=ki, kd=kd) for _ in range(3)
        ]
        self.heading_deg: float = 0.0
        self.estop_active: bool = False

    def trigger_emergency_stop(self) -> List[BTS7960Command]:
        """Aktif saat Emergency Button (pemutus 24V) ditekan atau kondisi darurat terdeteksi."""
        self.estop_active = True
        for pid in self.pids:
            pid.reset()
        return [drv.emergency_stop() for drv in self.drivers]

    def step(
        self,
        target_rpms: Tuple[float, float, float],
        delta_ticks: Tuple[int, int, int],
        dt: float,
        imu_heading_deg: float = 0.0,
    ) -> Tuple[List[float], List[BTS7960Command]]:
        self.heading_deg = imu_heading_deg
        if self.estop_active:
            return [0.0, 0.0, 0.0], [drv.emergency_stop() for drv in self.drivers]

        measured_rpms: List[float] = []
        commands: List[BTS7960Command] = []
        for idx in range(3):
            rpm = self.encoders[idx].ticks_to_rpm(delta_ticks[idx], dt)
            ctrl = self.pids[idx].update(target_rpms[idx], rpm, dt)
            cmd = self.drivers[idx].compute_pwm_channels(ctrl)
            measured_rpms.append(rpm)
            commands.append(cmd)
        return measured_rpms, commands


if __name__ == "__main__":
    base = MobileBaseController()
    dt = 0.02  # 50 Hz pada ESP32-S3
    target_rpms = (120.0, 120.0, -120.0)
    sample_ticks = (18, 17, -18)  # simulasi pembacaan 3 encoder PG45 dalam 20 ms
    rpms, cmds = base.step(target_rpms, sample_ticks, dt, imu_heading_deg=45.0)
    print(f"[Robot Trash Sorting — Mobile Base ESP32-S3] IMU BNO055 Heading={base.heading_deg:.1f} deg")
    for i, (rpm, cmd) in enumerate(zip(rpms, cmds), start=1):
        print(
            f"  Motor PG45 ({i}): Target={target_rpms[i-1]:6.1f} RPM | "
            f"Terukur={rpm:6.1f} RPM | BTS7960({i}) -> RPWM={cmd.rpwm:3d}, LPWM={cmd.lpwm:3d}"
        )
