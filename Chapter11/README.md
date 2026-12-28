# Analog Designer · Bab 11

Buka laporan Word untuk pembahasan dan Excel untuk data per skenario. Lihat juga tahapan/Tahapan.md untuk sketsa rekonstruksi. Folder simulasi memuat sumber dan hasil perhitungan.

## Menjalankan ulang

1. Ekstrak seluruh ZIP di tempat yang dapat ditulisi. Gunakan salinan terpisah untuk uji modifikasi.
2. Siapkan Python 3.12 dan ngspice 44.2 pada PATH. Uji perintah `ngspice -v`.
3. Dari folder simulasi jalankan `python -m pip install numpy scipy matplotlib`, kemudian `python sim.py`.
4. Bandingkan hasil.csv dengan lembar hasil di Excel. Perintah tersebut membuat ulang netlist, log, DAT, CSV dan kurva di folder simulasi. Laporan serta Excel adalah arsip hasil awal.
5. Untuk satu skenario, jalankan `ngspice -n -b N.cir`. Skrip lengkap dibutuhkan untuk perhitungan turunan.

## Membaca data

N adalah acuan. A, B dan C merupakan tiga gangguan terkontrol. Akhiran _fix menandai pengujian ulang. Angka menggunakan titik desimal. CSV menggunakan koma sebagai pemisah. Urutan kolom DAT mengikuti wrdata di netlist. Kolom awal adalah skala, diikuti nilai vektor. Pada AC setiap vektor berisi pasangan real dan imajiner dalam satuan SI.

## Konverter SAR

- N.dat memuat waktu, driver, pad, hold, clock, referensi, arus sumber referensi, kode lalu sepuluh pasangan tegangan DAC dan latch dari MSB ke LSB. Vektor c9 menyatakan nilai kode secara numerik, bukan tegangan perangkat logika.
- A mengurangi waktu perolehan. B menaikkan Rref. C menambahkan offset positif. Pulsa arus referensi mengikuti bobot biner dan tidak merepresentasikan setiap pola switching fisik. Replika DAC RC bertingkat menghitung trial berikut setelah keputusan sebelumnya tersedia. Ini model perilaku dengan lintasan analog yang disederhanakan.
- bit.csv memberikan 10 keputusan per kondisi. transisi.csv memuat ambang ideal dan offset, termasuk ambang negatif di luar rentang. sweep.csv mengevaluasi riwayat kanal dan fs. apertur.csv menghitung pergeseran waktu. spektrum.csv berasal dari FFT Python.
- Model diferensial dua simpul memakai kondisi awal pad = Vin dan Cs = tegangan kanal lama. Asumsi ini harus sama pada IC netlist.
