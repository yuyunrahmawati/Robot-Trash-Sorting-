# Bill of Materials (BOM), Distribusi Daya, & Pinout — Robot Trash Sorting (Mobile Base)

Dokumen ini merujuk langsung pada blok diagram perangkat keras [`system_block_diagram.jpg`](system_block_diagram.jpg) untuk **Mobile Base Patroli 3-Roda** pada proyek **Robot Trash Sorting**.

## 1. Blok Power & Distribution
| Komponen | Spesifikasi / Jalur | Fungsi pada Sistem |
| :--- | :--- | :--- |
| **LiPo Battery 12V** | 12V DC | Sumber daya sistem logika (`12V langsung` ke PDB dan ke input LM2596) |
| **Step-Down LM2596** | `IN: 12V` → `OUT: 5V` | Regulasi tegangan `+5V` untuk rel sensor, ESP32-S3, dan logika driver BTS7960 |
| **LiPo Battery 24V** | 24V DC | Sumber daya utama penggerak 3 motor DC PG45 |
| **Emergency Button** | Pemutus Jalur `24V` (*Hardware E-Stop*) | Memutus suplai daya 24V ke seluruh motor driver secara fisik saat darurat |
| **Power Distribution Board (PDB)** | `IN: 12V, 24V` \| `OUT: 3× 24V, +5V` \| `TERM: 5V` | Mendistribusikan daya 24V ke 3 driver BTS7960 dan logika +5V; ekspansi `Pin 11-16` ke `PDB Clust 1 (Pin 1-6)` |

## 2. Blok Control System, Sensor & Actuator
| Komponen | Jumlah | Spesifikasi & Fungsi |
| :--- | :---: | :--- |
| **ESP32-S3** | 1 | *Controller Utama* low-level: membaca 3 encoder PG45, IMU BNO055 (I2C), dan menghasilkan 3 pasang sinyal PWM/EN ke BTS7960 |
| **IMU BNO055** | 1 | Sensor 9-DOF absolut (I2C, logika 5V) untuk pembacaan orientasi (*heading/yaw*) saat robot berpatroli mengelilingi ruangan |
| **Motor DC PG45 + Rotary Encoder** | 3 | Aktuator penggerak 3 roda omni mobile base (7 PPR × gearbox 19.2 × quadrature 4× = 537.6 CPR) dengan *Motor Speed Feedback* |
| **Driver Motor BTS7960** | 3 | Dual Half-Bridge 43A (`24V Power & 5V Logic`) penggerak masing-masing motor DC PG45 melalui kanal `RPWM`/`LPWM` dan *feedback* arus `IS` (opsional) |

## 3. Tabel Konfigurasi Pinout ESP32-S3 (Sesuai Blok Diagram)
| Sub-Sistem | Modul | Sinyal / Kanal | Pin ESP32-S3 | Keterangan |
| :--- | :--- | :--- | :---: | :--- |
| **Sensor Orientasi** | IMU BNO055 | `SDA` | `IO18` | Bus I2C Data (`5V Logic`) |
| **Sensor Orientasi** | IMU BNO055 | `SCL` | `IO46` | Bus I2C Clock (`5V Logic`) |
| **Feedback Roda 1** | Encoder_PG45 (1) | `Channel A / B` | `IO12 / IO13` | `Pulse A/B` kecepatan Motor DC (1) |
| **Feedback Roda 2** | Encoder_PG45 (2) | `Channel A / B` | `IO14 / IO15` | `Pulse A/B` kecepatan Motor DC (2) |
| **Feedback Roda 3** | Encoder_PG45 (3) | `Channel A / B` | `IO03 / IO21` | `Pulse A/B` kecepatan Motor DC (3) |
| **Aktuator Roda 1** | Driver_BTS7960 (1) | `RPWM / LPWM` | `IO04 / IO05` | Daya PWM `M+/M-` ke Motor DC (1); `IS` opsional |
| **Aktuator Roda 2** | Driver_BTS7960 (2) | `RPWM / LPWM` | `IO07 / IO06` | Daya PWM `M+/M-` ke Motor DC (2); `IS` opsional |
| **Aktuator Roda 3** | Driver_BTS7960 (3) | `RPWM / LPWM` | `IO11 / IO10` | Daya PWM `M+/M-` ke Motor DC (3); `IS` opsional |

## 4. Alur Komunikasi Antarbagian (Low-Level ↔ Mid-Level ROS 2)
1. **Lapisan Daya & Keselamatan:** Baterai LiPo 24V melewati *Emergency Button* fisik sebelum mencapai PDB dan 3 driver BTS7960, sedangkan rel 5V (LM2596) tetap menyuplai ESP32-S3 dan sensor untuk diagnostik.
2. **Loop Tertutup Low-Level (ESP32-S3, 50 Hz / `dt = 20 ms`):** ESP32-S3 membaca pulsa kuadratur `Encoder_PG45 (1–3)` dan *heading* `IMU BNO055` via I2C, menghitung 3 sinyal kendali PID + Anti-Windup independen, lalu mengirim sinyal `RPWM/LPWM` ke `Driver_BTS7960 (1–3)`.
3. **Antarmuka ke Mid-Level (ROS 2 via Serial/micro-ROS):** ESP32-S3 menerima target kecepatan linear/angular (`cmd_vel`) untuk patroli ruangan dan mengirimkan telemetri odometri roda + orientasi IMU ke node ROS 2 (`robot_control` & `robot_navigation`).
