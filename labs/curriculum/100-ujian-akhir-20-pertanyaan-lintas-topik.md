# UC-100: Ujian akhir: 20 pertanyaan lintas topik

| | |
|---|---|
| Level | 5 - Pakar |
| Area | Ujian |
| Sumber materi | Seluruh materi |
| Jenis | TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 60 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Mengukur penguasaan seluruh kurikulum. Jawab tanpa melihat solusi, lalu cocokkan.

## Langkah

1. Jawab 20 pertanyaan di bagian jawaban (sembunyikan dulu jawabannya).
2. Nilai: >= 16 benar = siap; 12-15 = ulangi use case area yang salah; < 12 = ulangi dari level sebelumnya.

## Pertanyaan dan jawaban

<details><summary>1. Sebut tiga jaringan terpisah pada arsitektur NCP HGX.</summary>

E-W compute (InfiniBand), N-S tenant/in-band (Ethernet), storage; plus out-of-band manajemen.
</details>

<details><summary>2. Mengapa spine eBGP-everywhere memakai satu ASN bersama?</summary>

Menyederhanakan (transit saja); konsekuensinya spine tidak saling melihat loopback karena AS-path loop.
</details>

<details><summary>3. Hitung bandwidth IB 400G, MTU 4092, overhead 42 B.</summary>

400 x 4092/4134 = 395,9 Gbps.
</details>

<details><summary>4. Apa yang menentukan LID dan siapa yang memberikannya?</summary>

Subnet Manager saat inisialisasi; berbeda dari GUID tetap pabrik.
</details>

<details><summary>5. Aturan komunikasi PKEY?</summary>

full-full ya, full-limited ya, limited-limited tidak.
</details>

<details><summary>6. Mengapa BFD untuk AI fabric?</summary>

Konvergensi sub-detik; timer BGP 9 detik membuat job training berhenti.
</details>

<details><summary>7. Apa itu polarisasi ECMP dan solusinya?</summary>

Aliran besar bertumpuk di satu jalur karena hash L3; hash L4/flowlet/adaptive routing/spraying.
</details>

<details><summary>8. Overhead VXLAN dan MTU underlay yang aman?</summary>

50 byte; underlay 9216 untuk host 9000.
</details>

<details><summary>9. Beda VNI dan VLAN?</summary>

VLAN lokal per leaf; VNI global per segmen overlay.
</details>

<details><summary>10. Apa bedanya EVPN Type-2, Type-3, Type-5?</summary>

MAC/IP, inclusive multicast (VTEP flood list), prefix IP.
</details>

<details><summary>11. Mengapa symmetric routing lebih skalabel?</summary>

Leaf tidak perlu semua subnet; routing di ingress dan egress via L3 VNI.
</details>

<details><summary>12. Mengapa MTU tidak konsisten berbahaya?</summary>

Paket besar dijatuhkan, ping kecil tetap normal sehingga sulit dideteksi.
</details>

<details><summary>13. Apa itu MIG dan batasnya?</summary>

Partisi GPU hingga 7 instance terisolasi per GPU; 56 per sistem 8 GPU.
</details>

<details><summary>14. Beda kategori node dan software image di BCM?</summary>

Kategori = konfigurasi bersama; image = isi filesystem node.
</details>

<details><summary>15. Prioritas role di BCM?</summary>

Kategori 250, overlay 500 default (0-1000 kecuali 250/750), node 750.
</details>

<details><summary>16. Fungsi ibdiagnet -pc?</summary>

Membersihkan counter sebelum periode uji.
</details>

<details><summary>17. Fungsi UFM topology compare?</summary>

Membandingkan topologi saat ini dengan snapshot master untuk menemukan perubahan.
</details>

<details><summary>18. Apa yang dilakukan GPU Operator?</summary>

Mengotomasi driver, toolkit, device plugin, DCGM exporter, MIG manager.
</details>

<details><summary>19. Mengapa training butuh storage baca cepat dan cache?</summary>

Dataset dibaca berulang tiap epoch dengan urutan acak.
</details>

<details><summary>20. Bagaimana membuktikan isolasi tenant?</summary>

Uji negatif otomatis di tiap lapisan dan audit konfigurasi, bukan hanya uji positif.
</details>
