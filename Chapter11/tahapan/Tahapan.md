# Rekonstruksi setelah belajar

Setiap diagram menunjukkan penambahan fungsi. Sambungan rangkaian lengkap dapat diperiksa pada skema dan netlist.

## 11A

Simpan Vin sebagai Q = CsVin. Uji sisa muatan kanal sebelumnya dengan tegangan awal 0,2 dan 1,2 V.

![11A](11A.png)

## 11B

Bandingkan dengan 0,6 V. Offset memindahkan ambang. Uji tegangan tepat di bawah setengah skala.

![11B](11B.png)

## 11C

Gunakan trial DAC yang dapat diubah. Uji waktu pemantapan setelah langkah terbesar.

![11C](11C.png)

## 11D

Bentuk CDAC kecil 4C, 2C, C dan dummy C. Pelat atas menyimpan keadaan. Peralihan 4C menggeser ambang sebesar Vref/2.

![11D](11D.png)

## 11E

Skalakan ke 512C hingga C dan dummy C. Jumlah 1.024C. Uji ketidaksesuaian bobot MSB di sekitar kode 512.

![11E](11E.png)

## 11F

Urutkan uji, keputusan dan penyimpanan. Periksa tegangan saat latch menutup pada setiap slot.

![11F](11F.png)

## 11G

Masukkan impedansi dan C lokal referensi. Pantau arus dan droop ketika MSB dialihkan.

![11G](11G.png)
