# Analog Designer · Bab 16

Buka laporan Word dan file Excel di direktori utama. Folder gambar memuat skema dan kurva. Ekstrak seluruh isi ZIP sebelum menjalankan ulang.

## Reproduksi

1. Gunakan salinan kerja. Pastikan Python 3.12 dan ngspice 44.2 tersedia. Periksa dengan `ngspice -v`.
2. Jalankan `python -m pip install numpy scipy matplotlib`.
3. Dari folder simulasi jalankan `python sim.py`. Program menulis kembali netlist, log, DAT, CSV dan grafik perhitungan. Excel, Word dan gambar dokumentasi tetap merupakan salinan awal. Beberapa CSV seperti daftar batas atau pemetaan adalah lembar desain statis.
4. Bandingkan hasil.csv dengan lembar hasil. Jalankan satu netlist menggunakan `ngspice -n -b nama.cir` dengan nama yang sesuai. Untuk penilaian turunan gunakan skrip lengkap.

DAT mengikuti urutan wrdata. Kolom pertama adalah skala analisis. Nilai AC berikutnya berpasangan real dan imajiner. Besaran dasar mengikuti SI kecuali dinyatakan pada nama kolom. CSV menggunakan pemisah koma dengan titik desimal.

## SYS-ANALOG-01

Sistem menggunakan sinyal aman yang dinormalisasi. Daya dihitung dari pasangan sinus bertanda. Uji droop memakai kode unipolar 16 bit tersendiri. Contoh itu tidak mengubah skala uji daya Q1.15.

- hasil.csv berisi metrologi PF, suhu dan skew. VI0, VI20 dan VI1 membandingkan integrasi SPICE. DSP.csv dan PGA.csv menguji amplitudo kecil dan harmonik ke-20 dengan akumulator 64 bit.
- droop.csv memakai keluaran D0, D140, D220 dan D300 dari ngspice. Clock.csv (nama berkas clock.csv) memakai hitungan tepi ideal per 10 µs. Kolom fix bernilai 0 sebelum dan 1 sesudah perbaikan. Kolom lolos_salah menjumlahkan interval rusak yang diterima. Monitor nyata memerlukan batas toleransi, analisis lintas domain dan uji kegagalan clock acuan.
- variasi.csv adalah 1.000 percobaan Python dua variabel. Penerima CMOS diuji terpisah. reg_01_12.csv dan sistem.csv memuat status verifikasi serta bukti yang belum tersedia.

### Catatan tinjauan teknis tertulis

1. Bagaimana mengisolasi fase? Pertahankan amplitudo lalu ubah hanya skew. Hasil model Q15 dan integrasi SPICE mendekati persamaan kosinus.
2. Mengapa BOR tidak cukup? Vref telah bergeser pada 1,58 V walaupun ambang BOR 1,55 V belum dilewati.
3. Bagaimana menangani clock rusak? Tandai interval tidak valid, kunci fault dan lanjutkan waktu melalui acuan independen sampai syarat pemulihan terpenuhi.
4. Kapan PGA dibutuhkan? Saat arus kecil menghasilkan galat kuantisasi melebihi alokasi. Uji lagi noise dan settling perangkat sesudah perpindahan kode.
5. Mengapa keputusan NO-GO? Kelayakan analog, karakterisasi keamanan, verifikasi IP, layout dan persetujuan belum lengkap.

Dokumen ini adalah catatan analisis. Tidak ada rapat resmi, tanda tangan penanggung jawab, penerimaan pemasok atau pengecualian yang dilaporkan. Status rilis G1–G10 belum disahkan.
