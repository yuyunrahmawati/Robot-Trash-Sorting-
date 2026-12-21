# Robot Trash Sorting (`robot-trash-sorting`)

Repositori **Monorepo** untuk pengembangan **Robot Trash Sorting** — sebuah *Smart Autonomous Patrolling Trash-Sorting Bin* berbasis arsitektur kendali berlapis (*Hardware*, *Low-Level Control*, *Mid-Level Control*, hingga *High-Level Control*) dengan pipeline CI/CD terintegrasi.

## Konsep Sistem & Perbedaan dengan Smart Bin Konvensional
- **Konsep Pemilahan (Modul Atas — Tahap Lanjutan):** Mengadopsi mekanisme *Automatic Smart Trash Bin* (referensi: tempat sampah silinder pintar yang mendeteksi dan memilah sampah otomatis ke kompartemen sesuai jenisnya).
- **Inovasi Utama (Mobile Patrol Base — Tahap Saat Ini):** Berbeda dengan *smart trash bin* statis yang diam di satu sudut ruangan, robot ini dilengkapi **Mobile Base 3-Roda (Omni/Holonomic)** sehingga mampu **bergerak otonom berpatroli mengelilingi ruangan** untuk menghampiri titik-titik pembuangan sampah.
- **Status Pengembangan Saat Ini:** Fokus pengembangan saat ini berada pada perancangan dan implementasi **Mobile Base** (sistem daya 12V/24V, kendali 3 motor DC PG45 ber-encoder, 3 driver BTS7960, sensor IMU BNO055, dan kontroler utama ESP32-S3).

## Blok Diagram Sistem Hardware (Mobile Base)
![Blok Diagram Sistem Robot Trash Sorting](hardware/system_block_diagram.jpg)

## Spesifikasi Perangkat Keras Utama (Mobile Base)
- **Controller Utama:** **ESP32-S3** (menjalankan loop kendali PID + Anti-Windup untuk 3 motor dan pembacaan orientasi IMU).
- **Sistem Daya & Distribusi:**
  - **LiPo Battery 12V** → jalur langsung `12V` & step-down **LM2596 (`12V → 5V`)** untuk rel logika dan sensor `+5V`.
  - **LiPo Battery 24V** → melalui **Emergency Button (Pemutus 24V)** menuju **Power Distribution Board (PDB)** (`OUT: 3× 24V, +5V`, terhubung ke `PDB Clust 1 Pin 1-6` via `Pin 11-16`).
- **Sensor & Umpan Balik (`5V Logic`):**
  - **IMU BNO055 (I2C):** `SDA = IO18`, `SCL = IO46` (umpan balik orientasi/*heading* saat berpatroli).
  - **3× Rotary Encoder PG45 (`Pulse A/B`):**
    - `Encoder_PG45 (1)`: `A = IO12`, `B = IO13`
    - `Encoder_PG45 (2)`: `A = IO14`, `B = IO15`
    - `Encoder_PG45 (3)`: `A = IO03`, `B = IO21`
- **Driver & Aktuator (`24V Power & 5V Logic`):**
  - **3× Motor Driver BTS7960 (43A)** + **3× Motor DC PG45 (+ Encoder PG45)**:
    - `Driver_BTS7960 (1)`: `RPWM/LPWM = IO04, IO05`
    - `Driver_BTS7960 (2)`: `RPWM/LPWM = IO07, IO06`
    - `Driver_BTS7960 (3)`: `RPWM/LPWM = IO11, IO10`

## Struktur Monorepo (Sesuai Contoh 5.2 Modul)
```text
robot-trash-sorting/
├── hardware/                   # Blok diagram sistem, BOM, & konfigurasi pinout ESP32-S3
├── firmware/                   # Low level: Kendali PID 3 motor PG45 + BTS7960 + BNO055 + unit test
├── ros2_ws/src/
│   ├── robot_description/      # URDF mobile base 3 roda + mounting smart bin
│   ├── robot_control/          # ros2_control, parameter 3 motor PG45 & BTS7960
│   ├── robot_navigation/       # Rute patroli ruangan (Nav2/SLAM)
│   └── robot_perception/       # Deteksi & klasifikasi sampah modul atas Smart Bin (tahap lanjutan)
├── docker/                     # Lingkungan build yang reproducible
├── docs/                       # ADR arsitektur & release notes
└── .github/workflows/          # Pipeline CI/CD GitHub Actions
```

## Cara Menjalankan Simulasi & Unit Test
```bash
# Menjalankan simulasi kendali PID Mobile Base (3 Motor PG45 + BTS7960 + BNO055)
python3 firmware/pid_controller.py

# Menjalankan unit test
python3 -m unittest discover -s firmware/tests -v
```
