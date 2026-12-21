# Bab 7 · Analog Designer

Baca laporan Word lalu buka Analisis_Bab_7.xlsx. Gambar PNG memuat skema dan hasil simulasi. Angka mentah dan program ada di folder simulasi. Excel merupakan salinan hasil saat laporan dibuat.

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

Pada AC, urutan vektor adalah gerbang, drain, x, filter dan ADC. Pada transien, urutannya ADC, x dan replika akuisisi h. Respons gangguan dibandingkan dengan kanal N. akuisisi.csv menyapu Rout, Ron, kapasitor dan waktu. Kolom drop2k_dB bertanda negatif untuk pelemahan.
