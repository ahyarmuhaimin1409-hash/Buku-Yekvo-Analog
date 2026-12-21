# Bab 8 · Analog Designer

Baca laporan Word lalu buka Analisis_Bab_8.xlsx. Gambar PNG memuat skema dan hasil simulasi. Angka mentah dan program ada di folder simulasi. Excel merupakan salinan hasil saat laporan dibuat.

## Reproduksi

1. Ekstrak ZIP ke direktori yang dapat ditulis. Simpan salinan bila ingin mempertahankan semua data asli.
2. Gunakan Python 3.12 dan ngspice 44.2 atau versi kompatibel. Pastikan perintah ngspice tersedia di PATH.
3. Masuk ke folder simulasi dan jalankan `python -m pip install numpy scipy matplotlib` kemudian `python sim.py`.
4. Skrip membangun ulang netlist, menjalankan ngspice, memperbarui DAT, LOG, CSV dan kurva. Untuk satu netlist jalankan `ngspice -n -b N.cir` dari folder tersebut. Word dan Excel tidak diperbarui otomatis.
5. Bandingkan hasil.csv dengan lembar hasil. Jika parameter diubah, sesuaikan juga model analitik independen. Pernyataan assert memeriksa kesamaan regresi dan acuan pada simulasi asli.

## Membaca bukti

N adalah nominal, A/B/C adalah gangguan sesuai urutan buku. A_fix, B_fix dan C_fix adalah regresi. Perbaikan yang mengembalikan nilai nominal menguji kausalitas. Tidak ada klaim kelulusan untuk beban atau bias di luar kontrak.

- .cir berisi parameter, rangkaian, stimulus serta perintah analisis. .log adalah keluaran ngspice. Kolom pertama .dat adalah skala sweep, waktu dalam s, frekuensi dalam Hz atau skala OP. Berikutnya mengikuti urutan wrdata, satu pasang real dan imajiner per vektor AC. Besaran dasar dalam SI.
- hasil.csv mencatat pengukuran. Nilai waktu −1 berarti belum masuk toleransi hingga akhir jendela. model.csv berisi prediksi analitik. Titik digunakan sebagai pemisah desimal.
- Model MOS Level 1 edukatif pada suhu 27 °C dengan kapasitor eksplisit. Semua data berasal dari simulasi. Bukti tidak mencakup layout, PDK industri maupun pengukuran fisik.

L3G2 berarti 3 pF dan gain 2. A_L3G2 adalah pengulangan kombinasi itu setelah perbaikan A. Uji 8C melepas pembatas. _t.cir mengukur respons tertutup dan transien. _t_tr.dat memuat waktu, Vo, x, s dan u. Gangguan masuk pada 12 µs dan dilepas pada 15 µs. tertutup.csv menyimpan gain linier. variasi.csv menyapu A0, p1, p2, G dan besar simpangan. Estimasi pulih berupa ΔV/SR + ln(ΔV/20 µV)/(2πfc) memakai SR asumsi 10 V/µs, tanpa waktu penyimpanan muatan nonlinear. err2k_pct adalah 100/|1+T|. Rentang waktu 1–4 µs untuk langkah kecil dan 6–9 µs untuk langkah besar.
