# Analog Designer · Bab 12

Buka laporan Word untuk pembahasan dan Excel untuk data per skenario. Lihat juga tahapan/Tahapan.md untuk sketsa rekonstruksi. Folder simulasi memuat sumber dan hasil perhitungan.

## Menjalankan ulang

1. Ekstrak seluruh ZIP di tempat yang dapat ditulisi. Gunakan salinan terpisah untuk uji modifikasi.
2. Siapkan Python 3.12 dan ngspice 44.2 pada PATH. Uji perintah `ngspice -v`.
3. Dari folder simulasi jalankan `python -m pip install numpy scipy matplotlib`, kemudian `python sim.py`.
4. Bandingkan hasil.csv dengan lembar hasil di Excel. Perintah tersebut membuat ulang netlist, log, DAT, CSV dan kurva di folder simulasi. Laporan serta Excel adalah arsip hasil awal.
5. Untuk satu skenario, jalankan `ngspice -n -b N.cir`. Skrip lengkap dibutuhkan untuk perhitungan turunan.

## Membaca data

N adalah acuan. A, B dan C merupakan tiga gangguan terkontrol. Akhiran _fix menandai pengujian ulang. Angka menggunakan titik desimal. CSV menggunakan koma sebagai pemisah. Urutan kolom DAT mengikuti wrdata di netlist. Kolom awal adalah skala, diikuti nilai vektor. Pada AC setiap vektor berisi pasangan real dan imajiner dalam satuan SI.

## Model PLL

- N.dat memuat waktu, galat dalam siklus, tegangan kapasitor, tegangan kendali terbatas, frekuensi keluaran dan frekuensi pembagi. Angka frekuensi dalam netlist memakai tegangan sebagai representasi numerik Hz.
- A mengubah R. B menggeser frekuensi pusat. C memberi gangguan setelah akuisisi di Python sehingga netlist fase C dan N setara. Nilai waktu kunci −1 berarti tidak terkunci sesuai kriteria. Angka −1 pada lima metrik tepi berarti tidak dievaluasi untuk kondisi tidak terkunci atau target selain 200 MHz.
- ring0 sampai ring4 adalah uji inverter tiga tingkat dengan beban efektif dihitung saat membangun netlist. Sumber Vcontrol menunjukkan titik sweep. Pengubahan Vcontrol saja tanpa menghitung kembali C tidak menala osilator.
- loop.csv memberi respons linear. tuning.csv menyimpan kurva ideal. ring.csv memberi bukti startup SPICE. N_tepi dan C_tepi memuat cuplikan 1.000 tepi pertama dari 40.000. spektrum.csv hanya mencakup bagian acak. adc.csv memuat galat pada sampel yang dibagi 2.000.

## Diskusi lanjutan

1. Frekuensi rata-rata tidak mengukur ketepatan waktu tepi individual.
2. Tegangan C menyimpan koreksi. Kebocoran atau pulsa CP tidak seimbang mengubahnya.
3. Bandwidth lebih lebar mengurangi sebagian gangguan VCO namun meneruskan lebih banyak derau referensi.
4. Gain VCO besar memudahkan tuning dan memperkuat konversi ripple menjadi modulasi fase.
5. Injeksi nada kecil pada referensi dan kendali secara bergantian membedakan respons low-pass referensi dari respons high-pass gangguan VCO.
6. Untuk pulsa UP dan DOWN berdurasi sama, integralkan arus. Muatan bersih bukan nol merupakan tanda awal mismatch.
7. Kendali dekat batas dapat kehabisan ruang koreksi ketika suhu berubah.
8. Nada periodik dan derau acak dapat bertahan saat frekuensi sudah terkunci.
9. Kemiringan masukan dan sisa galat aperture Bab 11 membatasi ketelitian clock.
10. Jika clock langsung dari referensi memenuhi resolusi waktu, jitter, daya dan latensi dengan biaya lebih rendah, kebutuhan PLL perlu ditinjau ulang.
