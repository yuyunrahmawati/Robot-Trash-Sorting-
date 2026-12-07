# Release Notes — Robot Trash Sorting `v0.1.0`

**Tanggal Rilis:** 26 November 2026  
**Tag Rilis:** `v0.1.0`  
**Repositori:** `https://github.com/yuyunrahmawati/Robot-Trash-Sorting-.git`

## Ringkasan Rilis
Rilis perdana (`v0.1.0`) untuk sistem **Robot Trash Sorting** dengan arsitektur monorepo yang mengintegrasikan kendali *low-level* motor **PG45 Rotary Encoder** dan driver arus tinggi **BTS7960 (43A)**.

## Manifes Versi Rilis `v0.1.0`
| Lapisan Sistem | Komponen / Artefak | Versi / Identitas |
| :--- | :--- | :--- |
| **Hardware** | Skematik & Pinout PG45 + BTS7960 | `hw-rev-A` |
| **Low-Level Control** | Firmware PID + Anti-Windup (`firmware/pid_controller.py`) | `fw-v0.1.0` |
| **Mid-Level Control** | Konfigurasi `ros2_control` & URDF (`ros2_ws/src/`) | `v0.1.0` |
| **High-Level Control** | Konfigurasi Persepsi Klasifikasi Sampah (`robot_perception`) | `v0.1.0` |
| **CI/CD Pipeline** | GitHub Actions Unit Test (`robot-ci.yml`) | `ci-v1` |

## Fitur Utama & Peningkatan
1. **Kendali Kecepatan & Posisi PG45:** Pembacaan *quadrature encoder* 537.6 CPR untuk menjaga kestabilan laju konveyor pemilah sampah.
2. **Driver BTS7960 Dual-PWM:** Pengaturan kanal `RPWM` dan `LPWM` dilengkapi *deadband* dan pemutus arus darurat (*Emergency Stop*).
3. **Integrator Anti-Windup (`feature/anti-windup`):** Mencegah *integral windup* dan *overshoot* berlebih ketika konveyor atau lengan pemilah sempat tertahan beban sampah berat.
4. **Continuous Integration (CI):** Setiap *push* dan *Pull Request* diverifikasi secara otomatis melalui *unit test* pada GitHub Actions.
