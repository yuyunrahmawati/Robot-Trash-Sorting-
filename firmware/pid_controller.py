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
