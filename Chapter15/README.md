# Analog Designer · Bab 15

Buka laporan Word dan file Excel di direktori utama. Folder gambar memuat skema dan kurva. Ekstrak seluruh isi ZIP sebelum menjalankan ulang.

## Reproduksi

1. Gunakan salinan kerja. Pastikan Python 3.12 dan ngspice 44.2 tersedia. Periksa dengan `ngspice -v`.
2. Jalankan `python -m pip install numpy scipy matplotlib`.
3. Dari folder simulasi jalankan `python sim.py`. Program menulis kembali netlist, log, DAT, CSV dan grafik perhitungan. Excel, Word dan gambar dokumentasi tetap merupakan salinan awal. Beberapa CSV seperti daftar batas atau pemetaan adalah lembar desain statis.
4. Bandingkan hasil.csv dengan lembar hasil. Jalankan satu netlist menggunakan `ngspice -n -b nama.cir` dengan nama yang sesuai. Untuk penilaian turunan gunakan skrip lengkap.

DAT mengikuti urutan wrdata. Kolom pertama adalah skala analisis. Nilai AC berikutnya berpasangan real dan imajiner. Besaran dasar mengikuti SI kecuali dinyatakan pada nama kolom. CSV menggunakan pemisah koma dengan titik desimal.

## Rangkaian C01–C31

Lembar kartu dan gambar konektivitas menghubungkan fungsi dengan pengujian. Angka pada terminal R, C dan sumber mengikuti urutan netlist. MOS memakai urutan D G S B. Gambar ini menunjukkan konektivitas, bukan layout. Untuk sumber perilaku baca ekspresi pengendali di .cir. Tabel C30 berada pada PFD.csv, dengan satu gambar PFD.

- ota.cir, bridge.cir dan ring.cir merupakan sumber dasar yang harus tetap bersama sim.py. Sumber bridge berasal dari rangkaian enam MOS pada hlm. 362. Makro 90 transistor dari penguji belum disediakan.
- C01–C31 menguji satu metrik nominal masing-masing. C14 memakai tegangan keluaran pada 1 mV AC diferensial. Untuk gain lihat macro.csv. macro_N_op.dat berisi skala, VBN, VTAIL, VLEFT, VOUT, arus catu, arus MREF, MTAIL, M1–M4 dan gm M1. Transien mengikuti sumber SIN pada INP dengan INN statis sebagaimana contoh buku.
- keluarga.csv menyaring sensitivitas RC dan derau termal resistor. Hasil bukan derau lengkap atau sweep transistor sembilan keluarga. F1.csv, F2.csv dan F3.csv menyimpan tiga eksperimen formal. Arus puncak F2 dihitung dari CL × max|dVo/dt|.
- F1 mengganti bias PMOS M7 mengikuti catu. Perbaikan mengasumsikan PMOS VTH rendah untuk cermin dan pemilihan lebar M4 per catu. Implementasi bank trim belum dimodelkan. F2 mengembalikan beban port dari 40 ke 5 pF. F3 mengurangi impedansi sumber kembali menjadi 5 Ω.

### Lima pertanyaan pembelaan

1. Bagaimana membedakan λ dari mismatch? Sapu tegangan keluaran sambil mempertahankan Iref dan amati slope.
2. Mengapa C14 melambat dengan CL? Pole bergeser hampir dua kali dengan gain tetap saat CL digandakan.
3. Apa sebab F1? Margin M1 dan M7 menjadi negatif walaupun M5 masih jenuh.
4. Mengapa mengecek AC dan langkah? F2 menunjukkan PM dan residu berubah pada beban tinggi sekalipun gain rendah frekuensi tetap.
5. Mana yang dibuktikan pada C30? Urutan UP dan DOWN ideal. Waktu reset fisik belum diukur.
