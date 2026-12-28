# Hasil revisi Bab 0–16
Buku kerja • Analog Designer / Kuntjoro Pinardi / Edisi mahasiswa 2026
## Keputusan desain
Rangkaian diferensial Bab 4 memenuhi kontrak nominal pada 3.731 titik setelah penyesuaian lebar transistor ekor. Rantai penguat Bab 6 memenuhi batas akuisisi pada kondisi TT yang diuji. Sistem Bab 16 tetap NO-GO untuk rilis. Bukti derau, fase lintas kondisi dan implementasi fisik masih membatasi keputusan.
|Bab|Hasil yang diperbarui|Halaman|
|---|---|---|
|0 dan 3|Koreksi model masukan dan delapan jawaban Exit Gate|2|
|4|Uji gangguan, regresi dan batas ICMR|3|
|4|Integrasi bias, sapuan gabungan dan CMRR|4|
|6 dan 11|Akuisisi diferensial dan pembanding dinamis|5|
|12 dan 15|PLL diskret dan penelusuran rangkaian asing|6|
|14|Pembelaan layout pasangan diferensial dan cermin arus|7|
|16|Audit 12 pengujian dan keputusan perbaikan|8–9|
## Cara membaca bukti
Angka bertanda ngspice berasal dari simulasi rangkaian. Angka model berasal dari persamaan atau logika yang dihitung di Python. Hasil arsip menggunakan berkas awal pada commit e5e5eb9. Batas yang diusulkan di sini hanya dipakai untuk menilai latihan terkait.
Dokumen ini memperbarui status lama pada bagian yang disebutkan. Bab 1, 2, 5, 7–10 dan 13 tetap mengikuti laporan awal. Nomor halaman buku mengacu pada angka tercetak. Berkas pendukung ada di folder Perbaikan, kecuali jika jalur bab disebutkan.
## Integritas penilaian
Pilihan akhir Bab 7–16 dipertahankan. Catatan awal yang tidak pernah dibuat tetap berstatus post-study only. Riwayat perubahan jawaban, pembelaan lisan, persetujuan penguji dan data silikon memerlukan bukti dari kegiatan sesungguhnya.
# Model sumber dan pilihan topologi
Bab 0.8 dan 3.12 • Buku hlm. 12–13 dan bagian akhir Bab 3
## Mengapa dua nilai settling berbeda?
Untuk R = 1 kΩ dan C = 300 pF, τ = 300 ns. Saat sumber naik dari 0,2 ke 1,2 V, tegangan ideal setelah 1 µs adalah 1,2 − exp(−1 µs / τ) = 1,164326 V. Pada netlist, sumber membutuhkan 1 ns untuk naik. Selama interval itu arus pengisian lebih kecil daripada respons langkah ideal.
|Sumber|Tegangan sampel|Galat terhadap 1,2 V|
|---|---|---|
|Langkah ideal|1,164326 V|35,674 mV|
|Ramp linier 1 ns|1,164266 V|35,734 mV|
|ngspice awal|1,164267 V|35,733 mV|
Faktor koreksi ramp ialah (τ/tr) × [exp(tr/τ) − 1]. Selisih sekitar 59 µV terhadap langkah ideal konsisten dengan bentuk sumber. Untuk toleransi 1 mV, gunakan waktu sedikitnya 2,074 µs dari awal ramp. Koreksi sudah masuk ke ODT Bab 0.
## Delapan keputusan pada Exit Gate
|Pertanyaan|Dasar keputusan|
|---|---|
|1 • Polaritas|Arus drain yang naik memperbesar jatuh tegangan RD. Keluaran CS turun.|
|2 • Beban|RD sejajar ro dan RL. Pada contoh 3.1, gain turun dari −33,75 ke −15,88.|
|3 • Follower|Gate menarik arus kecil. Resistansi keluaran rendah menjaga tegangan pada beban 5 kΩ.|
|4 • Port arus|Gate tetap membuat perubahan kecil di source mengubah VGS. Zin mendekati 1/gm.|
|5 • Degenerasi|RS mengurangi gm efektif menjadi gm/(1 + gmRS) sekaligus mengurangi sensitivitasnya.|
|6 • Headroom|Periksa VDS terhadap VDSsat sepanjang ayunan, termasuk di lembah.|
|7 • Topologi|Tentukan besaran sumber, impedansi, polaritas dan ayunan yang diperlukan penerima.|
|8 • Diagnosis|Ukur port pertama yang melanggar kontrak. Amplitudo keluaran dapat menyamarkan beban sensor.|
Bukti tiap jawaban dan pertanyaan transfer tersimpan di Chapter3/Revisi/Exit_Gate_3.md.
# Tiga kegagalan terkendali
Bab 4.9–4.10 • Buku hlm. 71–72 • Simulasi ulang ngspice
## 4A • Resistansi ekor terbatas
Dengan vd = 0 dan RD1 = RD2 = 10 kΩ, prediksi arus ekor adalah 91 µA + Vtail/100 kΩ. Kenaikan VCM menaikkan Vtail terlebih dahulu. Kedua cabang tetap seimbang sehingga memeriksa selisih keluaran saja akan melewatkan kegagalan.
|Sapuan VCM 1,5–3 V|IT minimum|IT maksimum|Rentang lolos|
|---|---|---|---|
|91 µA dan 100 kΩ|95,037 µA|109,769 µA|1,904–2,107 V|
|Pulih • 100 µA ideal|100,000 µA|100,000 µA|1,500–3,000 V|
Uji pulih memakai langkah yang sama, 1 mV. Sumber ideal mengisolasi penyebab kegagalan. Implementasi menggunakan bias transistor diuji terpisah pada halaman berikutnya.
## 4B • Ketidaksamaan ambang
Kenaikan VTH M2 dari 0,800 menjadi 0,810 V mengurangi arus M2. Pada VCM 2 V dan vd nol, ID1 = 51,622 µA dan ID2 = 48,378 µA. Keluaran diferensial −32,438 mV memberi titik nol sekitar −10 mV, di luar batas usulan ±1 mV.
Setelah VTH M2 dikembalikan ke 0,800 V, sapuan −20 hingga +20 mV dengan langkah 0,1 mV menghasilkan 50 µA per cabang dan titik nol pada vd = 0. Dalam implementasi fisik, kesamaan parameter ideal perlu diganti dengan anggaran mismatch dan pengujian offset.
## 4C • Titik pertama di luar batas
Pada bias asli 1,1134 V dan vd = 1 mV, sapuan 0–6 V memberikan interval IT = 99–101 µA dari 1,500 sampai 2,523 V. Dari 2 V ke bawah, titik gagal pertama ialah 1,499 V. Ke atas, titik gagal pertama ialah 2,524 V. Ketelitian pembacaan 1 mV.
M3 masih memenuhi batas saturasi pada 1,416 V dan M1 pada 5,266 V. Bagian di atas catu 5 V hanya untuk diagnosis. Perubahan arus mendahului kehilangan saturasi. Batasi VCM kerja ke 1,55–2,45 V dan uji ulang seluruh rentang vd.
Bukti • A_A.dat, A_fix.dat, B_B.dat, B_fix.dat dan C.dat. Urutan kolom mengikuti wrdata di netlist terkait setelah kolom sapuan.
# Penguat dengan bias Bab 2
Bab 4.11 • Buku hlm. 72–73 • Pembelaan desain
## Dari referensi ke pasangan diferensial
Inti beta-multiplier 3,3 V Bab 2 memakai RS 5,24 kΩ, startup dan bank beban semula. VBN = 0,898384 V mengendalikan Mt memakai model Bab 2 dengan VTH 0,7 V. Arus mengalir dari rel 5 V melalui dua RD 10 kΩ, Mx dan My, lalu Mt menuju ground bersama. Gate Mx/My menerima VCM ± vd/2. Keluaran adalah Va − Vb.
Pada IT = 100 µA, setiap cabang membawa 50 µA dan masing-masing drain berada di 4,5 V. Perkiraan gm = 316 µS memberi Ad = −3,162 V/V. Perubahan VDS pada Mt memodulasi arus sehingga batas atas VCM menjadi kasus kritis.
|W Mt, L = 1 µm|IT minimum|IT maksimum|Titik lolos|
|---|---|---|---|
|50,000 µm|99,270 µA|101,031 µA|3.649 / 3.731|
|49,925 µm|99,122 µA|100,880 µA|3.731 / 3.731|
## Uji penerimaan
Sapuan meliputi 91 nilai VCM dari 1,55–2,45 V dan 41 nilai vd dari −20 sampai +20 mV. Setelah penyesuaian, gain lokal −3,2441 hingga −3,2390 V/V memenuhi ±5%. Margin saturasi terkecil 248,8 mV. Saat vd nol, selisih keluaran berada di bawah 1 pV pada model simetris.
Model KCL mandiri mengasumsikan startup padam dan menyelesaikan arus dua cabang dengan biseksi. Selisih maksimum terhadap ngspice adalah 0,000096 µA pada IT dan 0,027 µV pada keluaran. Kedua model memakai parameter Level 1 yang sama.
## AC pada 1 kHz dengan 10 pF per drain
|RD2|Magnitudo Ad|Magnitudo Acm|CMRR|
|---|---|---|---|
|10,0 kΩ|3,24406|Di bawah 10⁻¹²|Simetri ideal|
|10,1 kΩ|3,26005|0,0000950|90,71 dB|
Eksitasi AC 1 V diterapkan bergantian pada vd dan VCM. Ketidakseimbangan 1% mengubah gerakan bersama menjadi tegangan diferensial. Hasil simetris tidak menetapkan CMRR perangkat nyata. Uji DC dan AC ini belum menguji startup transien, variasi proses atau toleransi fabrikasi W.
Bukti • kontrak50.csv, kontrak49.csv, mandiri.csv, cmrr10000.csv dan cmrr10100.csv.
# Akuisisi dan keputusan ADC
Bab 6.9–6.12 dan 11.12 • Buku hlm. 100–103 dan 246
## Bab 6 • Penguat dua tahap dengan beban sampling
Netlist TT dari Chapter6/Revisi/N.cir menerima langkah diferensial −20 ke +20 mV dengan waktu naik 1 ns. Kedua keluaran mengikuti buffer ideal masing-masing, dilanjutkan Rout, Ron 1 kΩ dan kapasitor 5 pF. Pengukuran dilakukan 100 ns setelah akhir tepi. Acuan akhir diambil pada 1,6 µs.
|Kondisi|Rout|τ cabang|Galat diferensial|Batas 0,5 LSB|
|---|---|---|---|---|
|Nominal|500 Ω|7,5 ns|0,009 LSB|Lolos|
|Gangguan|3 kΩ|20 ns|22,704 LSB|Gagal|
|Ulang pulih|500 Ω|7,5 ns|0,009 LSB|Lolos|
Ayunan aktual dari −0,39852 ke +0,39852 V. Satu LSB = 1,2 V / 4.096. Kenaikan resistansi memperlambat aliran muatan ke Cs. Pertahankan Rout rendah dan ukur ulang saat buffer transistor, pembebanan balik serta sakelar fisik tersedia. Ron konstan mewakili fase akuisisi saja.
## Bab 11 • Pembanding regeneratif
Uji ngspice memakai pembanding dinamis 11 MOS, catu 1,8 V, kapasitor keluaran 500 fF per sisi dan impedansi sumber 5 kΩ dengan 2 pF. Selisih masukan 10, 100, 1.000 dan −1.000 µV dikombinasikan dengan pergeseran VTH sebesar 0 atau ±500 µV dan kopling 0 atau 2 fF.
|Vin|ΔVTH|Kopling|Waktu ke 0,9 V|Tanda keputusan|
|---|---|---|---|---|
|+10 µV|0|0|23,228 ns|Benar|
|+10 µV|+500 µV|2 fF|16,243 ns|Salah|
|+10 µV|0|2 fF|23,176 ns|Benar|
Seluruh 24 kasus mencapai beda keluaran 0,9 V sebelum 261 ns. Empat kasus salah tanda ketika kenaikan ambang melebihi sinyal positif. Kopling 2 fF memicu gangguan diferensial puncak sekitar 144 µV. Prioritaskan pengurangan offset dan isolasi input. Uji ulang dengan beban DAC, derau dan statistik mismatch sebelum menerima desain.
Bukti • afe_nom.dat, afe_rusak.dat, afe_pulih.dat, komparator.csv dan netlist sa_*.cir.
# PLL dan analisis makro
Bab 12 dan 15 • Buku hlm. 272 dan 363–365
## Bab 12 • Menguji penguncian dari kondisi awal rendah
Model diskret memperbarui galat fase setiap 100 ns. Frekuensi referensi 10 MHz, pembagi 20, target 200 MHz. Kapasitor mulai pada 0,2 V. Setiap siklus, lebar pulsa efektif mengikuti selisih waktu setelah dikurangi zona mati. Muatan mengubah tegangan kapasitor. Jatuh tegangan pada R 12,5 kΩ memberi koreksi langsung.
|Parameter|Nilai yang disapu|
|---|---|
|KVCO|40, 50 dan 60 MHz/V|
|Zona mati|0 dan 200 ps|
|Perbedaan arus UP terhadap DOWN|−5%, 0%, +5% dari 50 µA|
|Kapasitansi tambahan|0 dan 20 pF di atas 100 pF|
Dalam 36 kasus, frekuensi masuk dan bertahan di dalam ±0,1% sampai akhir jendela 200 µs mulai 4,6–8,3 µs. Galat fase akhir setara −180,31 hingga +199,04 ps. Zona mati menghentikan koreksi saat kesalahan masih kecil. Verifikasi fase harus tetap terpisah dari syarat frekuensi.
Batas model • F0 tepat 200 MHz pada 0,9 V. Osilator diasumsikan sudah berosilasi. Uji ini tidak membuktikan startup fisik pada suhu rendah. Dalam sapuan awal 243 kondisi, 54 tetap berada di luar jangkauan. Tambahkan pemilih pita dan ulangi pemeriksaan rentang sebelum menilai waktu kunci.
## Bab 15 • Challenge C
Pada macro_N.cir, RREF dan MREF menetapkan VBN. MTAIL menentukan jumlah arus pasangan M1/M2. VLEFT mengendalikan cermin M3/M4. Ketika INP naik terhadap INN, arus M1 bertambah, M4 menyuplai lebih banyak arus dan M2 menarik lebih sedikit. VOUT naik.
Arsip macro.csv menunjukkan gain sekitar 238 V/V. Beban 1 ke 2 pF menggeser bandwidth dari 158,49 ke 79,43 kHz. Setelah 1 pF dipulihkan, bandwidth kembali ke 158,49 kHz. Jika bias juga berubah, periksa titik kerja sebelum menyimpulkan bahwa beban menjadi penyebab tunggal.
Untuk makro 90 transistor, kelompokkan gate bersama dan jalur DC, ukur titik kerja, lalu telusuri simpul impedansi tinggi. Uji CMFB dengan eksitasi bersama bila terdapat dua keluaran. Identifikasi kompensasi lewat respons loop. Netlist ujian belum tersedia sehingga hasil enam MOS hanya berlaku pada contoh tersebut.
# Pembelaan layout dua sel
Bab 14.6 • Primitive Layout Defense • Buku hlm. 299
## Susunan unit dan pusat geometris
Setiap sel memakai empat unit A dan empat unit B dengan orientasi yang sama. Urutan baris pertama D–A–B–B–A–D dan kedua D–B–A–A–B–D. D adalah dummy tepi. Jarak pusat 6 µm horizontal dan 12 µm vertikal. Rerata posisi kelompok A dan B sama, yaitu (15, 6) µm. Koordinat merupakan usulan latihan.
|Aspek|Pasangan diferensial|Cermin arus 1 banding 1|
|---|---|---|
|Kelompok|A dan B membentuk dua transistor masukan. Bagi W total setiap sisi menjadi empat unit paralel.|A terhubung sebagai dioda referensi. B membentuk salinan arus dengan W/L total sama.|
|Simetri|Samakan arah gate, panjang drain, jumlah via dan lingkungan dummy. Buat pertemuan source di tengah.|Samakan kontak source dan distribusi gate. Pusat yang sama mengurangi pengaruh gradien linier.|
|Parasitik|ΔR drain mengubah offset. ΔC mengubah fase sehingga sinyal bersama muncul di keluaran diferensial.|ΔR source mengubah VGS efektif. Perbedaan VDS menambah galat akibat modulasi panjang kanal.|
|Body dan return|Untuk NMOS bulk bersama, ikat body ke VSS bersih. Samakan jarak tap dan jauhkan return digital.|Pakai jalur source berbentuk bintang dan tap simetris. Cek tegangan well atau substrat sesuai PDK.|
|Uji ekstraksi|Bandingkan R dan C tiap drain, offset pada vd nol, CMRR dan gain sebelum serta sesudah ekstraksi.|Sapu Vout dengan Iref tetap. Bandingkan Io/Iref, VGS lokal, IR drop dan batas compliance.|
## Uji penolakan rancangan
Pada 50 µA, beda jalur 20 Ω memberi 1 mV. Untuk dua jalur RC 10 kΩ dan 10 pF pada 1 MHz, tambahan 20 Ω dan 50 fF menghasilkan |H1−H2| sebesar 0,315%. Menurunkannya menjadi 2 Ω dan 5 fF memberi 0,10 mV dan 0,0315%. Target latihan di bawah 0,5 mV dan 0,1% terpenuhi pada kasus kedua.
Pada cermin dengan λ = 0,02/V dan VDS acuan 1 V, selisih 100 mV memberi galat sekitar 0,196%. Samakan VDS sebelum menyalahkan geometri. Tolak sel jika rasio meleset lebih dari 0,5% pada rentang yang disepakati. Uji ini masih perlu PEX serta pemeriksaan DRC dan LVS perangkat.
Bukti • unit14.csv dan parasit14.csv. GDS awal Bab 14 menggambarkan jalur logam saja.
# Matriks regresi sistem
Bab 16 • REG-01 sampai REG-12 • Buku hlm. 397–398
## Tingkat bukti untuk setiap pengujian
Tabel menggabungkan arsip Chapter16/simulasi, pelengkap terdahulu dan model tambahan di folder Perbaikan. Status pengujian fisik dalam reg_01_12.csv tetap dipertahankan.
|ID|Hasil yang dapat diperiksa|Batas keputusan|
|---|---|---|
|01|DSP.csv memuat hasil nominal bersama variasi arus dan harmonik.|Konfirmasi rentang sensor dan kalibrasi alat.|
|02|Vektor fase 60° dan 120° menguji tanda daya aktif pada dua arah.|Periksa urutan kanal dan polaritas sensor fisik.|
|03|17 dari 36 kondisi gain, offset dan suhu memenuhi ±0,2%.|Karakterisasi offset di arus minimum. Model belum dikalibrasi.|
|04|Pada 50 Hz, pasangan 1,9 dan 2,1 kHz memberi −0,870% akibat fase.|Pasangan 1,99 dan 2,01 kHz memberi −0,087%. Uji lintas suhu.|
|05|Derau awal 0,712 µV melampaui 0,2 µV. Satu dari empat kandidat hitung lolos.|Ukur derau penguat depan dan periksa saturasi.|
|06|Pada 99 kHz, dua filter 1,9 dan 2,1 kHz memberi redaman 103,01 dan 100,40 dB.|Target 60 dB terpenuhi di satu frekuensi. Perlu sapuan alias penuh.|
|07|Gangguan catu • sampel salah yang diterima turun dari 18 ke 0 dalam empat skenario.|Uji ambang BOR dan VREF pada kondisi beban nyata.|
|08|Gangguan clock • sampel salah yang diterima turun dari 11 ke 0 dalam empat skenario.|Uji clock independen, kehilangan pulsa dan transisi pemulihan.|
|09|Pada amplitudo 0,8 V dan ambang 0,4 V, 160 ns terdeteksi pada 60 dari 100 fase.|Gunakan penahan kejadian untuk pulsa pendek. Ukur alarm palsu.|
|10|Dari 24 kondisi logika, hanya satu mengaktifkan valid.|Uji urutan muat, reset dan pemeriksaan pada register sebenarnya.|
|11|54 dari 81 variasi RC dan suhu memenuhi alokasi fase 0,15%.|Perlu variasi catu, data proses, mismatch dan PEX riil.|
|12|Pada 5 kΩ, 30 pF dan 100 fC, residu 1,277 mV setelah 1 µs.|Tunda valid hingga 2 µs dalam contoh ini. Ukur sakelar fisik.|
Jumlah kasus adalah cakupan skenario deterministik. Angka tersebut tidak mengestimasi yield produksi.
# Keputusan akhir dan reproduksi
Bab 16.12 • Buku hlm. 398–401 • SYS-ANALOG-01
## Derau arus minimum
Pada masukan 20 µV, anggaran derau 0,2 µV RMS. Dengan penguat awal berderau independen, derau ekuivalen masuk adalah akar dari jumlah kuadrat en,pra dan 0,712/G. Batas sinyal masuk dihitung dengan asumsi rentang awal 20 mV dan tanpa tambahan ruang ayun.
|G awal|Derau awal tambahan|Total RMS|Batas sinyal|Uji derau|
|---|---|---|---|---|
|1×|0 µV|0,712 µV|20 mV|Gagal|
|4×|0,10 µV|0,204 µV|5 mV|Gagal|
|8×|0,10 µV|0,134 µV|2,5 mV|Lolos model|
|8×|0,18 µV|0,201 µV|2,5 mV|Gagal|
Pilih 8× hanya di rentang arus kecil dan kembali ke 1× sebelum 2,5 mV dengan margin terhadap lonjakan. Tahan data saat pergantian gain hingga settling dan kalibrasi selesai. Derau 0,10 µV merupakan sasaran desain. Implementasi kandidat belum diukur.
## Alasan keputusan NO-GO
Perbedaan fase filter dapat dikurangi dengan pelacakan komponen. Galat harmonik pada 1 kHz tetap perlu dihitung kembali. Pada uji tamper, dua sampel berturut-turut melewatkan kejadian singkat. Perubahan waktu tunggu MUX juga mengurangi waktu akuisisi yang tersedia. Ulangi regresi lengkap setelah integrasi ketiga perubahan.
Tahan rilis sampai data sensor, makro yang memenuhi syarat, PDK, bukti fisik, hasil uji perangkat, persetujuan pengecualian bila ada dan berita acara tinjauan tersedia. Keputusan ini membatasi klaim produk pada bukti yang dapat ditelusuri.
## Menjalankan kembali eksperimen
Ekstrak seluruh ZIP ke salinan kerja. Dari folder Perbaikan jalankan python uji.py dengan NumPy, SciPy dan ngspice di PATH atau libngspice.so.0 pada Linux. Skrip menulis ulang data percobaan. Untuk sumber awal lihat README tiap bab. Data asli REG-07 dan REG-08 diringkas dari salah_diterima di regresi.csv per nilai fix.
Acuan • Kuntjoro Pinardi, Analog Designer — From Analog Gate to Silicon, Academic Student Edition, 2026. Repositori Buku-Yekvo-Analog, cabang master, commit e5e5eb9. Semua parameter tambahan yang dinyatakan sebagai asumsi berfungsi untuk eksperimen pendidikan.
