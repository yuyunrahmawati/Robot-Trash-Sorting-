# Changelog — Robot Trash Sorting

Seluruh perubahan penting pada proyek **Robot Trash Sorting** (*Autonomous Patrolling Smart Trash-Sorting Bin*) didokumentasikan mengikuti standar [Semantic Versioning](https://semver.org/).

## [v0.1.1] - 2026-12-22
### Changed & Added
- Menyelaraskan konsep arsitektur sistem ke **Mobile Base Patroli 3-Roda** (tahap saat ini) untuk membawa modul *Automatic Smart Trash Bin* (tahap lanjutan).
- Menambahkan blok diagram perangkat keras (`hardware/system_block_diagram.jpg`) dan tabel pinout lengkap **ESP32-S3**, **IMU BNO055 (IO18/IO46)**, **3× Encoder PG45**, **3× Driver BTS7960**, serta distribusi daya **LiPo 12V/24V + LM2596 + Emergency Button 24V** (`Refs #2`).
- Memperluas `firmware/pid_controller.py` dengan kelas `MobileBaseController` (koordinasi 3 motor PG45 + 3 BTS7960 + heading BNO055) dan menambah unit test menjadi 4 kasus uji.

## [v0.1.0] - 2026-11-26
### Added (`feat`)
- Struktur **Monorepo** standar robotika (`hardware/`, `firmware/`, `ros2_ws/src/`, `docker/`, `docs/`, `.github/workflows/`) beserta `.gitignore` dan `.gitattributes` (Git LFS).
- Modul `PG45Encoder`, `BTS7960Driver`, `PIDController` dengan **Integrator Anti-Windup**, unit test otomatis, dan pipeline GitHub Actions CI.
