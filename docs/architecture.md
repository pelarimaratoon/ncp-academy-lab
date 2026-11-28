# Arsitektur dan keputusan desain

## Dari NCP HGX ke laptop

Cluster NCP HGX H100 punya beberapa jaringan terpisah (outline kursus, Session 1):

| Jaringan | Teknologi di cluster nyata | Di lab ini |
|---|---|---|
| E-W compute fabric | InfiniBand (rail-optimized fat-tree, SM = UFM) | simulator `ibsim` + OpenSM (`labs/ib-sim`) |
| Storage fabric | InfiniBand atau Ethernet | tidak disimulasikan terpisah; konsep sama dengan compute |
| N-S in-band | Ethernet, switch Cumulus Linux, BGP unnumbered + EVPN-VXLAN | `bootcamp` (FRR + Linux + nv-lite) |
| Out-of-band mgmt | Ethernet 1G | `eth0` milik containerlab |
| Provisioning/kontrol | Base Command Manager, Slurm/K8s | hanya catatan ([study-map.md](study-map.md)) |

## Keputusan

### 1. FRR + Linux, bukan Cumulus VX
Cumulus VX hanya x86 dan tidak lagi dapat diunduh sebagai image mandiri; laptop target adalah ARM. Cumulus sendiri adalah Linux + FRR, jadi perilaku BGP/EVPN/bridge/bond/VRR di lab ini adalah perilaku stack yang sama. Image FRR resmi tersedia multi-arch (termasuk arm64), sehingga tidak ada emulasi x86.

### 2. Satu CLI belajar: nv-lite
Materi dan ujian memakai sintaks NVUE. nv-lite menerjemahkan `nv set` ke Linux/FRR sehingga konfigurasi di `labs/*/solution/*.nv` memakai sintaks materi apa adanya (dan bisa Anda bandingkan dengan NVIDIA Air). Batasannya didokumentasikan di [nv-lite.md](nv-lite.md).

### 3. eBGP everywhere dengan BGP unnumbered
Spine berbagi satu ASN, setiap leaf ASN sendiri. Tanpa iBGP/route reflector, ECMP didapat dari `multipath-relax`, dan tidak ada alamat link yang perlu dikelola. Konsekuensi yang dipelajari di Practice 05: spine tidak saling melihat loopback (AS-path loop prevention); itu tidak masalah karena spine hanya transit.

### 4. EVPN dengan VNI lokal-bermakna
VLAN bersifat lokal per leaf, VNI yang global (VLAN 10 di leaf1 dan VLAN 100 di leaf2 berbagi VNI 10). Routing antar-VNI memakai anycast gateway (VRR) dan L3 VNI per tenant VRF (symmetric IRB), sehingga leaf tidak perlu semua subnet.

### 5. Underlay MTU 9216, VXLAN 9166
VXLAN menambah 50 byte; host jumbo 9000 muat dengan sisa.

### 6. Container, bukan VM
Empat switch + empat host berjalan dalam sekitar 120 MiB. Konsekuensinya: fitur yang butuh kernel khusus (VRF, rdma_rxe) bergantung pada VM Docker ([runtime.md](runtime.md)), dan `preflight` mendeteksinya.

### 7. Verifikasi otomatis berbasis keadaan
`validation/verify.py` menunggu konvergensi lalu memeriksa fakta (sesi BGP Established, ECMP dua jalur, VNI mengenal VTEP remote, ping lintas VNI), bukan sekadar menjalankan perintah. Setiap praktik punya set cek sendiri.

## Hal yang sengaja tidak dilakukan
- Tidak menyalin slide/lab guide NVIDIA; panduan ditulis ulang dan hanya merujuk nomor unit.
- Tidak mengklaim PFC/ECN/DLB/RDMA tervalidasi. Itu butuh silikon dan NIC nyata (lihat bagian "Yang TIDAK divalidasi" di README).
- Tidak memasukkan kredensial lab, sertifikat, atau kuis dari folder pelatihan.
