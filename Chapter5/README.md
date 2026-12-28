# Bab 5 — Active Loads, Cascodes, and Intrinsic Gain

Contoh desain memakai MOSFET Level 1, tail ideal, VDD 1,8 V, VCM 0,95 V,
beban nominal 300 kΩ ke referensi 1,15 V, dan kapasitor 2 pF. Bulk NMOS
terhubung ke ground dan bulk PMOS ke VDD. Konvensi vd = VIN+ − VIN−,
dengan penguatan positif untuk keluaran yang dipilih.

- skema_bab5.png memetakan nomor transistor dan sambungan di mirror.cir.
- sweep.py menghitung sweep analitis independen dan menghasilkan sweep_bab5.png.
- simulate.py menjalankan simulasi dengan pustaka ngspice bersama.
- hasil_ngspice.txt menyimpan hasil .op, DC, AC, tiga gangguan, dan regresinya.
- cascode.cir adalah rangkaian uji cabang cascode NMOS dengan keluaran dijepit
  pada 0,95 V untuk mengisolasi dampak perubahan bias.
- mirror_error.cir adalah rangkaian uji untuk Evidence Check 5.4.

Jalankan python sweep.py dengan NumPy dan Matplotlib. Jalankan
python simulate.py pada Linux dengan libngspice.so.0 tersedia.

## Kriteria latihan

Gain berbeban ≥ 30 V/V, cakupan keluaran minimal 1,0–1,3 V untuk |vd| ≤ 5 mV,
offset keluaran terhadap 1,15 V ≤ 25 mV, margin saturasi MOS ≥ 50 mV,
dan pole keluaran ≥ 0,75 MHz. Semua ambang ini dipilih untuk contoh.
Untuk fixture cascode, uji pemulihan mensyaratkan kedua NMOS tetap saturasi
dengan margin ≥ 50 mV dan resistansi keluaran kembali setara kondisi awal.

## Urutan verifikasi

| Uji | Prediksi fisik | Pemeriksaan |
|---|---|---|
| Nominal | Masing-masing cabang sekitar 50 µA | .op, sweep vd, dan AC |
| 5A | RL turun → Rout efektif turun → amplitudo turun | Bandingkan gain dan pole, kembalikan RL dan ulangi |
| 5B | VCAS turun → simpul X turun → MLOW masuk triode | Periksa VDS MLOW terhadap 0,20 V, kembalikan VCAS dan ulangi |
| 5C | Lebar M4 naik → M4 memasok arus lebih banyak → OUT naik | Periksa arus cabang, offset, gain, dan margin sebelum serta sesudah perbaikan |

Uji berjalan pada 27 °C. Model Level 1 ini tidak memiliki model foundry,
distribusi mismatch, tail source fisik, ataupun parasitik layout. Status PVT,
mismatch statistik, dan integrasi ADC nyata tetap OPEN.

## Isi paket bukti

- Tiga netlist .cir dan simulate.py mereproduksi .op, sweep DC, sweep AC,
  uji cermin arus, dan tiga gangguan beserta regresinya.
- data/hasil_ngspice.txt berisi keluaran .op, metrik AC/DC, dan pengukuran cascode.
- data/*.dat berisi vektor mentah AC/DC dari ngspice. Versi .csv memakai
  nama kolom dan satuan yang eksplisit agar bisa dibuka di Excel.
- gambar/ memuat skema, sweep Python independen, dan kurva AC/DC dari ngspice.
- Perhitungan_dan_Hasil_Bab_5.xlsx memuat rumus yang dapat diedit pada
  lembar Hitungan manual, ringkasan SPICE, serta data AC dan DC nominal.

Jalankan dari folder hasil ekstraksi pada Linux:

    python simulate.py > data/hasil_ngspice.txt 2>&1
    python plot_hasil.py
    python sweep.py

Plot dan model analitis membutuhkan NumPy dan Matplotlib. plot_hasil.py juga
memastikan vektor AC/DC regresi 5A dan 5C sama dengan nominal dalam toleransi relatif 1e-7.
Angka di lembar Hasil SPICE disalin dari hasil run yang disertakan. Mengubah
asumsi pada lembar Hitungan manual menghitung ulang model analitis, sedangkan
hasil simulasi tetap merujuk ke run yang sama.
