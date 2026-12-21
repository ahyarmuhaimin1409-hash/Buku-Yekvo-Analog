# Analog Designer · Bab 13

Buka laporan Word dan file Excel di direktori utama. Folder gambar memuat skema dan kurva. Ekstrak seluruh isi ZIP sebelum menjalankan ulang.

## Reproduksi

1. Gunakan salinan kerja. Pastikan Python 3.12 dan ngspice 44.2 tersedia. Periksa dengan `ngspice -v`.
2. Jalankan `python -m pip install numpy scipy matplotlib`.
3. Dari folder simulasi jalankan `python sim.py`. Program menulis kembali netlist, log, DAT, CSV dan grafik perhitungan. Excel, Word dan gambar dokumentasi tetap merupakan salinan awal. Beberapa CSV seperti daftar batas atau pemetaan adalah lembar desain statis.
4. Bandingkan hasil.csv dengan lembar hasil. Jalankan satu netlist menggunakan `ngspice -n -b nama.cir` dengan nama yang sesuai. Untuk penilaian turunan gunakan skrip lengkap.

DAT mengikuti urutan wrdata. Kolom pertama adalah skala analisis. Nilai AC berikutnya berpasangan real dan imajiner. Besaran dasar mengikuti SI kecuali dinyatakan pada nama kolom. CSV menggunakan pemisah koma dengan titik desimal.

## REF-PMIC-01

N adalah nominal. A melepas startup. B memindahkan beban ke inti. C memberi δ = 4% sebagai satu contoh deterministik. A_fix, B_fix dan C_fix mengembalikan parameter desain. P000–P107 mengulang desain pulih untuk kombinasi catu, suhu, skala global, beban dan ramp. P adalah faktor perilaku dan T mengubah persamaan CTAT/PTAT secara eksplisit. Ini tidak setara dengan model corner dari foundry.

- Urutan DAT adalah waktu, VDD, q, X, Vout dan tegangan monitor ib. Tanda arus keluaran dibalik dalam tabel karena referensi arah sumber.
- PSRR.csv memakai model AC linear yang terpisah. stat.csv dan sampel.csv menyimpan hasil perhitungan statistik Python dengan deviasi rasio, bukan Monte Carlo perangkat di ngspice.
- Startup dan titik operasi akhir diambil dari transien. Uji PVT memakai kriteria yang sama. PSRR tidak memasukkan kopling substrat dan resonansi paket.

### Lima pertanyaan pembelaan

1. Mengapa tidak cukup corner? Faktor proses memindahkan keadaan bersama. MC rasio mengubah perbedaan dua elemen.
2. Apa yang membuktikan jalur startup perlu? q nol dan Vref tidak terbentuk ketika jalur dimatikan.
3. Mengapa penyangga diperlukan? Beban langsung 20 µA pada 10 kΩ menurunkan X 200 mV.
4. Bagaimana menguji dugaan mismatch? Tahan proses dan catu, ubah hanya distribusi rasio lalu bandingkan sebaran dengan seed sama.
5. Apa yang membatalkan kelayakan? Data mismatch fisik lebih lebar, catu tidak monoton atau arus beban yang melebihi kemampuan buffer.
