# Analog Designer · Bab 14

Buka laporan Word dan file Excel di direktori utama. Folder gambar memuat skema dan kurva. Ekstrak seluruh isi ZIP sebelum menjalankan ulang.

## Reproduksi

1. Gunakan salinan kerja. Pastikan Python 3.12 dan ngspice 44.2 tersedia. Periksa dengan `ngspice -v`.
2. Jalankan `python -m pip install numpy scipy matplotlib gdstk`.
3. Dari folder simulasi jalankan `python sim.py`. Program menulis kembali netlist, log, DAT, CSV dan grafik perhitungan. Excel, Word dan gambar dokumentasi tetap merupakan salinan awal. Beberapa CSV seperti daftar batas atau pemetaan adalah lembar desain statis.
4. Bandingkan hasil.csv dengan lembar hasil. Jalankan satu netlist menggunakan `ngspice -n -b nama.cir` dengan nama yang sesuai. Untuk penilaian turunan gunakan skrip lengkap.

DAT mengikuti urutan wrdata. Kolom pertama adalah skala analisis. Nilai AC berikutnya berpasangan real dan imajiner. Besaran dasar mengikuti SI kecuali dinyatakan pada nama kolom. CSV menggunakan pemisah koma dengan titik desimal.

## GDS dan ekstraksi latihan

Instal juga gdstk. Setiap file GDS berisi empat persegi panjang satu lapisan. PRE menggunakan model tanpa parasit praktis, sedangkan file PRE.gds adalah pola acuan untuk perbandingan dan tidak dipakai sebagai parasit PRE. NET X menghubungkan core ke buf. A dan B menghubungkan kedua sumber ke beban. G menghubungkan return lokal dan star. Lihat geometri.csv untuk hasil pembacaan GDS.

- R lembar = 0,1 Ω/kotak dan C area = 0,2 fF/µm² adalah hipotesis latihan.
- A, B dan C masing-masing mengubah geometri X, A dan G. Program membangun dan membaca kembali GDS perbaikan sebelum menjalankan netlist.
- DRC_demo hanya memeriksa lebar dan jarak vertikal. LVS_demo membandingkan label terminal per jalur terpisah dengan daftar pasangan. Tidak ada ekstraksi perangkat atau verifikasi produksi. PDK, deck pabrik, layout transistor lengkap, ekstraksi substrat dan sign-off masih terbuka.
- DAT transien berurutan waktu, X terhadap G, VA, VB dan G terhadap ground global.

### Lima pertanyaan pembelaan

1. Mengapa R kecil pada X tetap berisiko? C jalur panjang dikalikan 100 kΩ inti.
2. Mengapa pasangan dengan ukuran perangkat sama dapat berbeda? R kontak dan panjang jalur menggeser tegangan terminal.
3. Apa pengujian return bersama? Hubungkan dan putuskan stimulus arus sambil membandingkan G dan X lokal.
4. Apakah aturan lebar cukup? Tidak. Geometri lulus batas minimum masih dapat mempunyai R berlebih.
5. Dapatkah hasil dipakai untuk produksi? Diperlukan aturan PDK, LVS penuh dan ekstraksi berkopling untuk netlist akhir.
