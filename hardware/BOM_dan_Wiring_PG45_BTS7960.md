# Bill of Materials (BOM) & Wiring — Robot Trash Sorting

## 1. Komponen Utama Low-Level Control
| Komponen | Spesifikasi | Fungsi pada Robot Trash Sorting |
| :--- | :--- | :--- |
| **Motor DC PG45** | 12V–24V Planetary Gear Motor + Hall Encoder | Menggerakkan mekanisme pemilah sampah (sorter/conveyor) dengan presisi posisi & kecepatan |
| **Encoder PG45** | Quadrature Hall Effect Sensor (Channel A & B) | Umpan balik kecepatan (RPM) dan posisi sudut poros motor |
| **Driver Motor BTS7960** | Dual Half-Bridge 43A High Current Driver | Mengatur arah putaran dan tegangan efektif motor PG45 melalui sinyal `RPWM` dan `LPWM` |
| **Mikrokontroler** | ESP32 / STM32F4 | Menjalankan algoritma PID loop dengan waktu sampling tetap ($\Delta t = 20\text{ ms}$) |

## 2. Pemetaan Pin (Pinout) PG45 & BTS7960
### Encoder Motor PG45 (6 Kabel)
- **M+ (Merah):** Output `M+` dari driver BTS7960
- **M- (Hitam):** Output `M-` dari driver BTS7960
- **VCC (Biru):** `+3.3V / +5V` catu daya Hall sensor encoder
- **GND (Hijau):** `GND` logika mikrokontroler
- **C1 / Channel A (Kuning):** Pin Interupsi Eksternal `ENC_A`
- **C2 / Channel B (Putih):** Pin Interupsi Eksternal `ENC_B`

### Motor Driver BTS7960 (8 Pin Input Logika)
- **RPWM:** Sinyal PWM putar kanan / maju (0–255)
- **LPWM:** Sinyal PWM putar kiri / mundur (0–255)
- **R_EN & L_EN:** Enable H-Bridge (`HIGH` saat aktif, `LOW` saat *Emergency Stop*)
- **R_IS & L_IS:** Sensor arus beban berlebih (*current sense alarm*)
- **VCC & GND:** Tegangan logika mikrokontroler
