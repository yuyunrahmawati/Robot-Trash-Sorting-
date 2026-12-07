# Changelog — Robot Trash Sorting

Seluruh perubahan penting pada proyek **Robot Trash Sorting** didokumentasikan pada berkas ini mengikuti standar [Semantic Versioning](https://semver.org/).

## [v0.1.0] - 2026-11-26
### Added (`feat`)
- Struktur **Monorepo** standar robotika (`hardware/`, `firmware/`, `ros2_ws/src/`, `docker/`, `docs/`, `.github/workflows/`) beserta `.gitignore` dan `.gitattributes` (Git LFS).
- Modul pembacaan rotary encoder **Motor DC Planetary Gear PG45** (`PG45Encoder`) untuk konversi *quadrature ticks* ke RPM dan posisi derajat.
- Modul **Motor Driver BTS7960** (`BTS7960Driver`) dengan pemetaan sinyal dual PWM (`RPWM`, `LPWM`), *deadband*, dan fungsi keselamatan *Emergency Stop* (`R_EN`/`L_EN`).
- Algoritma kendali **PID** (`PIDController`) dengan fitur **Integrator Anti-Windup** (*clamping* & *conditional integration* saat PWM BTS7960 saturasi).
- Unit test otomatis (`firmware/tests/test_pid_controller.py`) dan pipeline GitHub Actions CI (`.github/workflows/robot-ci.yml`).

### Tuned (`tune`)
- Parameter PID disetel ke `Kp = 1.45`, `Ki = 0.60`, `Kd = 0.08` berdasarkan karakteristik beban konveyor dan lengan pemilah sampah.
