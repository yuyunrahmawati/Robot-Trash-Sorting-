# Release Notes — Robot Trash Sorting `v0.1.0`

**Tag Rilis:** `v0.1.0`  
**Repositori:** `https://github.com/yuyunrahmawati/Robot-Trash-Sorting-.git`

## Ringkasan Rilis
Rilis perdana (`v0.1.0`) untuk **Robot Trash Sorting** (*Autonomous Patrolling Smart Trash-Sorting Bin*) yang berfokus pada fondasi arsitektur monorepo dan kendali *low-level* **Mobile Base Patroli 3-Roda** berbasis **ESP32-S3**, **3× Motor PG45 Rotary Encoder**, **3× Driver BTS7960 (24V)**, dan **IMU BNO055**.

## Manifes Versi Rilis
| Lapisan Sistem | Komponen / Artefak | Versi / Identitas |
| :--- | :--- | :--- |
| **Hardware** | Blok Diagram Sistem & Pinout ESP32-S3 + 3× PG45 + 3× BTS7960 + BNO055 + LiPo 12V/24V | `hw-rev-B` |
| **Low-Level Control** | Firmware PID + Anti-Windup & `MobileBaseController` (`firmware/pid_controller.py`) | `fw-v0.1.1` |
| **Mid-Level Control** | URDF Mobile Base 3-Roda, `ros2_control`, & Rute Patroli Ruangan (`ros2_ws/src/`) | `v0.1.1` |
| **High-Level Control** | Rancangan Persepsi Modul Atas Smart Trash Bin (`robot_perception`) | `v0.1.0-planned` |
| **CI/CD Pipeline** | GitHub Actions Unit Test (`robot-ci.yml`) | `ci-v1` |
