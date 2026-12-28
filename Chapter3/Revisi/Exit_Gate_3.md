# 3.12 • Exit Gate

Diambil dari pembahasan Bab 3 dalam dokumen Bab 2. Rujukan angka mengikuti simulasi awal.

## 1. Mengapa CS/CE menghasilkan gain terbalik?

Input naik → arus naik → jatuh tegangan di R_D naik → output turun. g_m mengubah tegangan jadi arus, lalu R_out mengubah arus jadi tegangan besar.

Bukti — DC 3.1: −33,75; transfer DC turun (Gambar 3.9 C1)

## 2. Mengapa beban sebenarnya harus masuk perhitungan gain?

Beban paralel dengan R_D ∥ r_o sehingga R_out,eff turun. Gain = −g_m(R_D ∥ r_o ∥ R_L), jadi beban adalah bagian dari penguat.

Bukti — DC 3.1: 20 kΩ → −15,9; 3A: 5 kΩ → 2,60

## 3. Mengapa follower menjaga tegangan sekaligus memperbaiki drive?

Source mengikuti gate (umpan balik lokal, gain ≈ 1). Gate tidak membebani sumber (Z_in tinggi), sedangkan output ber-Z_out ≈ 1/g_m.

Bukti — DC 3.2: 20% → 94%; Z_out 321 Ω

## 4. Mengapa CG/CB memberi port arus dengan Z_in rendah?

Gate dipaku, sehingga perubahan kecil di source langsung mengubah V_GS dan arus. Z_in ≈ 1/g_m. Arus masuk tanpa membuat node bergerak banyak.

Bukti — DC 3.3: g_m ≥ 1 mS; K3: node 4,9 mV

## 5. Bagaimana degeneration menukar gain dengan linearitas dan ketahanan?

g_m,eff = g_m/(1+g_m·R_S). Gain dan sensitivitas dibagi faktor yang sama. Sebagian besar tegangan input jatuh di R_S yang linier.

Bukti — 3C: gain 15 → 10, THD 2,2 → 1,0%, sensitivitas −20 → −14,5%

## 6. Bagaimana headroom membatalkan hasil sinyal kecil yang benar?

Rumus sinyal kecil hanya berlaku di daerah kerja. Kalau titik Q ± ayunan keluar jendela, transistor masuk triode atau sinyal terpotong.

Bukti — 3.7: follower 0,17 V < 0,25 V; perbaikan naif 3C: V_DS 0,11 V, gain 0,84

## 7. Bagaimana memilih topologi dari kebutuhan sumber/beban?

Jawab 4 pertanyaan port (V atau I, toleransi beban sumber, kebutuhan blok berikut, drive/polaritas/swing). Coret yang gagal syarat mutlak, baru optimasi.

Bukti — 3.1, 3.8, 3.11

## 8. Bagaimana mengenali penyimpangan fisis pertama saat topologi salah?

Ukur di port yang kontraknya dilanggar, bukan di output akhir: terminal sensor (3B), R_out,eff (3A), g_m,eff (3C), node sensor (K3).

Bukti — 3.10 dan 3.11 K3 (output tetap 128 mV padahal node 12,4 mV)

## Transfer teknologi

Saat proses berubah, ulangi ekstraksi gm, ro, ambang, kapasitas, bias dan batas ayun. Kebutuhan port sumber dan beban, tanda gain, arah arus dan uji yang dapat menggugurkan pilihan topologi tetap menjadi dasar keputusan.
