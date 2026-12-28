<<<<<<< HEAD
# Analog Designer • Revisi Bab 0–16

Mulai dari [laporan terbaru](Perbaikan/Revisi_Analog.pdf) atau [versi teks](Perbaikan/Pembaruan.md). Laporan ini menjadi acuan pembaruan terhadap dokumen lama. Bab 0 dikoreksi dalam ODT. [Delapan jawaban Bab 3](Chapter3/Revisi/Exit_Gate_3.md) disatukan di foldernya. Bukti Bab 4, 6, 11, 12, 14, 15 dan 16 dirangkum di halaman 3–9. [Matriks Bab 16](Perbaikan/regresi16.csv) membedakan model dari bukti fisik.

Untuk mengulang eksperimen baru, ekstrak seluruh arsip di salinan kerja. Masuk ke folder Perbaikan dan jalankan `python uji.py` dengan NumPy, SciPy dan ngspice atau libngspice.so.0. File keluaran sebelumnya akan ditimpa. Nama grid49 merujuk lebar 49,925 µm dan grid50 merujuk 50 µm. Kolom pertama berkas DAT adalah nilai sapuan, kolom berikut mengikuti wrdata. Netlist sa memakai nama berdasarkan masukan µV, selisih ambang µV dan kopling fF. Ringkasan hasil eksekusi tersimpan di hasil_run.txt.

## Arsip awal
=======
# Analog Designer • Bab 0–16
>>>>>>> e5e5eb9e698423aca85924649e55ea45e705514b

Baca [laporan revisi](Revisi_Analog_Designer.pdf) bersama [buku kerja verifikasi](Verifikasi_Analog.xlsx). Laporan baru Bab 3 dan pelengkap Bab 6, 11, 12, 14 dan 16 berada di folder Revisi masing-masing. Pelengkap memperbarui bagian yang masih bertanda OPEN pada laporan lama sesuai batas pengujian yang dijelaskan. Berkas awal tetap disertakan.

Sumber awal [Buku-Yekvo-Analog](https://github.com/ahyarmuhaimin1409-hash/Buku-Yekvo-Analog/tree/497d527211fa5d08ac68a9f135f356a7b2af8103). Referensi tugas Kuntjoro Pinardi, *Analog Designer – From Analog Gate to Silicon*, edisi mahasiswa 2026. Gunakan nomor halaman tercetak. Folder Chaper5 diperbaiki menjadi Chapter5 dan Chapter3/Chapter3/spice disederhanakan menjadi Chapter3/spice. Paket ini tidak memperbarui GitHub secara otomatis.

## Daftar bab

- [Bab 0](Chapter0/) • berkas sumber
- [Bab 1](Chapter1/) • berkas sumber
- [Bab 2](Chapter2/) • berkas sumber
- [Bab 3](Chapter3/) • [Word revisi](Chapter3/Revisi/Laporan_Bab_3.docx)
- [Bab 4](Chapter4/) • berkas sumber
- [Bab 5](Chapter5/) • berkas sumber
- [Bab 6](Chapter6/) • [Word revisi](Chapter6/Revisi/Pelengkap_Bab_6.docx)
- [Bab 7](Bab_7_AFE_CMOS/) • berkas sumber
- [Bab 8](Bab_8_AFE_CMOS/) • berkas sumber
- [Bab 9](Bab_9_AFE_CMOS/) • berkas sumber
- [Bab 10](Bab_10_Analog_Designer/) • berkas sumber
- [Bab 11](Bab_11_Analog_Designer/) • [Word revisi](Bab_11_Analog_Designer/Revisi/Pelengkap_Bab_11.docx)
- [Bab 12](Bab_12_Analog_Designer/) • [Word revisi](Bab_12_Analog_Designer/Revisi/Pelengkap_Bab_12.docx)
- [Bab 13](Bab_13_Analog_Designer/) • berkas sumber
- [Bab 14](Bab_14_Analog_Designer/) • [Word revisi](Bab_14_Analog_Designer/Revisi/Pelengkap_Bab_14.docx)
- [Bab 15](Bab_15_Analog_Designer/) • berkas sumber
- [Bab 16](Bab_16_Analog_Designer/) • [Word revisi](Bab_16_Analog_Designer/Revisi/Pelengkap_Bab_16.docx)

## Reproduksi

Ekstrak ZIP secara utuh. Kerjakan di salinan karena simulasi menulis ulang data. Siapkan Python 3, NumPy, SciPy, gdstk dan ngspice 44.2 di PATH. Jalankan perintah dari direktori Revisi bab yang dipilih. Dokumen, grafik dan Excel merupakan salinan hasil pada saat penyusunan.

- **Bab 3** • Jalankan `python ulang.py` untuk 12 netlist. Untuk model independen buka direktori spice dan jalankan `python model_ch3.py` dengan matplotlib. Skema kontrak memakai gambar fig_311_k1 sampai k3 dari direktori tersebut. Hasil waktu dari wrdata memakai spasi walau beberapa berkas berekstensi .csv.
- **Bab 6** • Jalankan `python ulang.py` untuk tiga uji awal dan tahap TT. Lanjutkan `python prediksi.py` lalu `python uji.py` untuk 11 simulasi dua tahap. Periksa validasi.csv. Berkas *_dc.dat memuat Vin diferensial, tegangan gate diferensial, keluaran 1+/1−, keluaran 2+/2− dan kedua node ekor. Berkas *_ac.dat memuat frekuensi, gain tahap pertama dan total. Berkas *_tran.dat memuat waktu serta tegangan kapasitor pada uji terpisah. Model awal Bab 6 menggunakan pembagi resistif antartahap. Rangkaian revisi langsung menggerakkan gate kedua. C1 tabel revisi mengevaluasi port sensor. Kinerja driver sampling fisik dan seluruh antarmuka berbeban tetap perlu diuji.
- **Bab 11** • Jalankan `python uji.py` untuk sembilan simulasi latch. Berkas DAT berisi detik dan beda tegangan. Model Level 1 menggunakan kondisi awal ideal. 
- **Bab 12, 14 dan 16** • Jalankan `python uji.py` di masing-masing direktori. Bab 14 membaca GDS dan pembanding di ../simulasi. Bab 16 menambahkan model sensitivitas tanpa mengubah status uji fisik pada reg_01_12.csv. Lembar Eksternal, IP dan View di Excel melengkapi bab tersebut. Tautan riset pada baris MAKE menunjukkan konteks teknologi atau fungsi sejenis. Katalog pemasok tidak menyatakan kualifikasi proses.
- **Cakupan** • Bab lain dipertahankan dari sumber. Simulasi pendidikan tidak menggantikan pengukuran, persetujuan atau pengujian lisan. Status produk NO-GO. Hasil lama yang menyebut View C belum berjalan mengacu pada kondisi sebelum revisi.

## Sumber model Bab 6

Model NMOS di Chapter6/Revisi/sky berasal dari [SkyWater PDK Authors](https://github.com/google/skywater-pdk-libs-sky130_fd_pr/tree/main/cells/nfet_01v8) dan disertai lisensi Apache 2.0. Tiga berkas sky130_fd_pr__nfet_01v8__XX.corner.spice disimpan sebagai XX.spice untuk XX = tt, ss, ff. Model binned .pm3.spice dipertahankan. nom.inc menonaktifkan koefisien mismatch acak untuk perbandingan deterministik. stage_tt.cir menyesuaikan jalur pustaka, skala µm, nama node vgref dan pembentukan nama berkas keluaran dari netlist awal. Hanya model NFET yang digunakan, tanpa klaim kelulusan PDK lengkap.
