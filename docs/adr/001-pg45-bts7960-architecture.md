# ADR-001: Pemilihan Motor PG45 Ber-Encoder dan Driver BTS7960 untuk Robot Trash Sorting

## Status
Disetujui (Accepted)

## Konteks
Robot Trash Sorting membutuhkan aktuator yang memiliki torsi cukup besar untuk menggerakkan konveyor dan lengan pengarah sampah dengan beban bervariasi, sekaligus mampu dikendalikan kecepatannya secara presisi agar sampah tidak terlempar keluar jalur.

## Keputusan
1. Menggunakan **Motor DC Planetary Gear PG45** dengan **Hall Rotary Encoder** bawaan untuk umpan balik kecepatan (RPM) dan posisi secara *closed-loop*.
2. Menggunakan **Motor Driver BTS7960 (43A)** dengan skema dual PWM (`RPWM` dan `LPWM`) karena tahan terhadap lonjakan arus (*stall current*) saat mekanisme pemilah menahan beban sampah berat.
3. Mengimplementasikan pengendali **PID dengan Anti-Windup** pada lapisan *low-level firmware* untuk mencegah lonjakan *overshoot* ketika konveyor sempat tertahan beban.
