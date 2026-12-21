# Analog Designer · Bab 10

Buka laporan Word untuk pembahasan dan Excel untuk data per skenario. Lihat juga tahapan/Tahapan.md untuk sketsa rekonstruksi. Folder simulasi memuat sumber dan hasil perhitungan.

## Menjalankan ulang

1. Ekstrak seluruh ZIP di tempat yang dapat ditulisi. Gunakan salinan terpisah untuk uji modifikasi.
2. Siapkan Python 3.12 dan ngspice 44.2 pada PATH. Uji perintah `ngspice -v`.
3. Dari folder simulasi jalankan `python -m pip install numpy scipy matplotlib`, kemudian `python sim.py`.
4. Bandingkan hasil.csv dengan lembar hasil di Excel. Perintah tersebut membuat ulang netlist, log, DAT, CSV dan kurva di folder simulasi. Laporan serta Excel adalah arsip hasil awal.
5. Untuk satu skenario, jalankan `ngspice -n -b N.cir`. Skrip lengkap dibutuhkan untuk perhitungan turunan.

## Membaca data

N adalah acuan. A, B dan C merupakan tiga gangguan terkontrol. Akhiran _fix menandai pengujian ulang. Angka menggunakan titik desimal. CSV menggunakan koma sebagai pemisah. Urutan kolom DAT mengikuti wrdata di netlist. Kolom awal adalah skala, diikuti nilai vektor. Pada AC setiap vektor berisi pasangan real dan imajiner dalam satuan SI.

## Penguat beda

- N.cir memuat titik kerja, DC, mode bersama, AC dan noise. Nloop.cir menguji stabilitas. Ntran.cir merekam Vo, pad, hold, clock dan sumber bersama. Dummy ADC dipraisi 0,2 V. Transien dimulai dari Vid nol. OP terpisah memakai Vid 10 mV.
- A mengubah R4, B mengubah Riso, C mengubah kedua Rs menjadi 5 kΩ. C_fix mempertahankan Rs tinggi dengan buffer ideal. L15 dan L25 mengubah beban total. Rs0 adalah pendekatan 0,01 Ω.
- model.csv menyapu A0, Rs, R4 dan masukan. margin.csv berisi gain loop, margin gain dan CMRR. Kolom Beban_uV menghitung penurunan kaki positif. Tanda negatif residu menunjukkan hold sedikit lebih besar dari target. Ambang langkah 1 mV. Waktu −1 menandakan belum memenuhi batas.
- Saat 1 V harus berpindah dalam 2 µs, arus rata-rata minimum untuk 20 pF adalah 10 µA. Dalam rekaman N, puncak absolut arus Riso sekitar 177 µA pada rangkaian stimulus termasuk overload. Nilai ini bukan batas maksimum driver.
- Gunakan jaringan nominal Riso 1 kΩ, Ron 500 Ω dan Cpad 15 pF untuk studi ADC. Toleransi R dan perilaku sumber dinamis, PSRR, buffer serta redaman interferensi eksternal belum terverifikasi.
