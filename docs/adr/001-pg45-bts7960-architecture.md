# ADR-001: Arsitektur Mobile Base Patroli 3-Roda (ESP32-S3, 3× PG45, 3× BTS7960, IMU BNO055)

## Status
Disetujui (Accepted)

## Konteks
Berbeda dengan *Automatic Smart Trash Bin* statis yang hanya diam di satu tempat, Robot Trash Sorting dirancang agar mampu **berpatroli mengelilingi ruangan secara otonom** sambil membawa modul tempat sampah pemilah pintar di atasnya. Pada tahap pengembangan saat ini, tim memfokuskan implementasi pada **Mobile Base** yang handal dan aman.

## Keputusan
1. Menggunakan **3× Motor DC Planetary Gear PG45** ber-encoder kuadratur (537.6 CPR) untuk sistem penggerak 3-roda omni yang lincah bermanuver di dalam ruangan.
2. Menggunakan **3× Motor Driver BTS7960 (43A)** bertenaga **LiPo 24V** yang dilindungi **Emergency Button pemutus 24V** secara fisik, terpisah dari rel logika **5V (LiPo 12V → LM2596)**.
3. Menggunakan **ESP32-S3** sebagai kontroler utama *low-level* yang membaca **3× Encoder PG45** dan **IMU BNO055 (I2C: IO18/IO46)** untuk kendali kecepatan PID + Anti-Windup dan stabilisasi orientasi patroli.
