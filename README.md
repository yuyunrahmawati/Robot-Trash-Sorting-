# Robot Trash Sorting (`robot-trash-sorting`)

Repositori **Monorepo** untuk pengembangan sistem **Robot Trash Sorting** berbasis arsitektur kendali berlapis (*Hardware*, *Low-Level Control*, *Mid-Level Control*, hingga *High-Level Control*) dengan pipeline CI/CD terintegrasi.

## Spesifikasi Perangkat Keras Utama
- **Aktuator Penggerak & Konveyor/Lengan Pemilah:** Motor DC Planetary Gear **PG45** dilengkapi **Rotary Encoder** (7 PPR pada poros motor, rasio reduksi gearbox 1:19.2, efektif 134.4 PPR atau 537.6 counts/rev quadrature).
- **Motor Driver:** Dual H-Bridge High-Current **BTS7960** (43A) dengan sinyal kendali `RPWM`, `LPWM`, `R_EN`, dan `L_EN` (rentang PWM `-255` hingga `+255`).
- **Mikrokontroler Low-Level:** STM32 / ESP32 (Pembacaan interupsi encoder PG45 & loop kendali kecepatan PID untuk BTS7960).

## Struktur Monorepo (Sesuai Contoh 5.2 Modul)
```text
robot-trash-sorting/
├── hardware/                   # Skematik KiCad, BOM, wiring PG45 & BTS7960, tautan CAD
├── firmware/                   # Low level: Kendali PID motor PG45 & driver BTS7960 + unit test
├── ros2_ws/src/
│   ├── robot_description/      # URDF/Xacro, mesh (LFS)
│   ├── robot_control/          # ros2_control, hardware interface PG45 + BTS7960
│   ├── robot_navigation/       # Nav2, SLAM / kinematika konveyor pemilah
│   └── robot_perception/       # Deteksi & klasifikasi jenis sampah (AI)
├── docker/                     # Lingkungan build yang reproducible
├── docs/                       # Arsitektur, ADR, panduan, release notes
└── .github/workflows/          # Definisi pipeline CI/CD (GitHub Actions)
```

## Cara Menjalankan Simulasi & Unit Test PID
```bash
# Menjalankan simulasi kendali PID motor PG45 + driver BTS7960
python3 firmware/pid_controller.py

# Menjalankan unit test
python3 -m unittest discover -s firmware/tests -v
```

## Rilis & Versi
Lihat [CHANGELOG.md](CHANGELOG.md) dan [docs/RELEASE_NOTES_v0.1.0.md](docs/RELEASE_NOTES_v0.1.0.md) untuk rincian rilis `v0.1.0`.
