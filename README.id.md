# NCP HGX Fabric Lab (lokal, Apple Silicon / laptop)

[English](README.md) | **Bahasa Indonesia**

Lab jaringan untuk materi **NCP HGX H100 Administration**, yang bisa dijalankan di laptop tanpa switch fisik, tanpa akun vendor, dan tanpa emulasi x86.
Strukturnya mengikuti repo referensi `ai-rocev2-lab` (arsitektur, IP schema, config per tahap, validasi otomatis, dokumen batasan), tetapi diadaptasi ke materi Anda: **Cumulus Linux + NVUE** (Day 3-4) dan **InfiniBand** (Day 2).

| Bagian materi | Di lab ini | Berjalan di |
|---|---|---|
| Day 3-4: Cumulus Linux, VLAN, bond/LACP, STP, SVI/VRR, BGP unnumbered, VXLAN-EVPN | 2 leaf + 2 spine + 4 host (FRR + Linux) dengan CLI `nv` buatan sendiri (**nv-lite**) | Docker Desktop (Practice 01-06) |
| Day 4: VRF dan symmetric routing (L3 VNI) | Practice 07 | OrbStack (tanpa langkah tambahan) atau Colima (perlu `modprobe vrf`), lihat [docs/runtime.md](docs/runtime.md) |
| Day 2: InfiniBand (SM, LID/GUID, routing, ibdiagnet-style tools) | Simulator fabric rail-optimized (ibsim + OpenSM) | Docker Desktop |
| Day 1, 5: HGX/MIG/storage, BCM, Kubernetes | Catatan belajar + peta materi (tidak bisa dijalankan tanpa GPU/BCM) | [docs/study-map.md](docs/study-map.md) |

> **Bukan Cumulus Linux asli.** Cumulus VX tidak lagi tersedia sebagai image mandiri dan hanya x86. Lab ini menjalankan FRR (routing stack yang sama dengan Cumulus) di atas Linux, dan `nv-lite` menerjemahkan perintah `nv set ...` dari materi ke FRR/Linux. Untuk NVUE asli gunakan NVIDIA Air. Detail batasan: [docs/nv-lite.md](docs/nv-lite.md) dan bagian "Yang TIDAK divalidasi" di bawah.

## Topologi

```
            spine3 ───────── spine4
            │    \          /    │          swp3-4 antar-spine: peerlink (MLAG tidak diemulasi)
         swp1    swp2    swp1    swp2
            │      \      /      │
          swp1      swp1 swp2     swp2
            leaf1 ═══════ leaf2             swp5-6 antar-leaf: dipakai latihan bond/LACP
         swp8 swp9      swp8 swp9
          │     │        │     │
        host1 host2    host3 host4          eth2 di setiap host (sama dengan lab guide)
```

Nama node dan port identik dengan lab guide NVUE di materi, sehingga perintahnya bisa diketik apa adanya.

## Mulai cepat

Prasyarat: Docker Desktop (atau Colima/OrbStack) yang sedang berjalan, `make`, Python 3.9+. Alokasikan >= 6 GiB RAM ke VM Docker.

```bash
make preflight     # cek Docker, CPU, kernel VM (VRF? bond? VXLAN?) dan beri tahu lab mana yang bisa jalan
make build         # build image switch / host / ibsim (butuh internet sekali)
make up            # deploy topologi (containerlab berjalan di dalam container)
make solve P=05    # terapkan solusi Practice 05 ke semua switch dan host
make verify P=05   # cek otomatis (menunggu konvergensi BGP/EVPN/STP)
make shell N=leaf1 # masuk ke leaf1; coba: nv config diff, vtysh, bridge vlan show
make down
```

Mode belajar (tanpa melihat solusi): `make reset`, lalu ketik sendiri perintah dari panduan di `labs/pNN-*/README.md`:

```bash
make shell N=leaf1
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv config diff
nv config apply
```

Antarmuka visual **NCP Lab Studio** (topologi hidup, edit topologi, konsol, config `nv`, dan **kurikulum 116 use case** lengkap dengan langkah, solusi, terapkan, dan verifikasi): `make ui`, lalu buka http://127.0.0.1:8088/ ([docs/ui.md](docs/ui.md)).

InfiniBand: `make ib-up`, `make ib-shell`, `make verify P=ib`. Panduan: [labs/ib-sim/README.md](labs/ib-sim/README.md).

## Menjalankan, mengedit, dan menghentikan lab

### Start
1. Buka **Docker Desktop** dan tunggu statusnya hijau (Running). Semua perintah `make` dijalankan dari folder proyek.
2. Pertama kali saja: `make preflight` lalu `make build`.
3. Hidupkan lab yang Anda mau:

| Yang dijalankan | Perintah | Cek |
|---|---|---|
| Lab bootcamp (4 switch + 4 host) | `make up` | `make status` |
| Simulator InfiniBand | `make ib-up` | `make ib-shell` |
| Use case UC1 (fabric rail-optimized, topologi terpisah) | `make uc UC=1 A=up` | `make verify P=uc1` |
| UI visual | `make ui` (Ctrl-C untuk berhenti) | buka http://127.0.0.1:8088/ |

Setelah `make up`, lab berada di kondisi pabrik (port semua down). Pilih salah satu: `make solve P=05` untuk memuat jawaban sebuah praktik, atau `make reset` lalu konfigurasi sendiri.

### Edit
| Yang diubah | Cara |
|---|---|
| Konfigurasi switch (paling sering) | `make shell N=leaf1`, ketik `nv set ...`, `nv config diff`, `nv config apply`. Atau lewat UI: klik node, tab **Config nv** |
| Konfigurasi lewat file | Edit `labs/pNN-*/solution/leaf1.nv` di editor, lalu `docker exec clab-ncp-bootcamp-leaf1 nvl load /labs/pNN-<nama>/solution/leaf1.nv --apply` (folder `labs/` ter-mount langsung ke switch, jadi perubahan terlihat tanpa build ulang) |
| Alamat/rute host | `make shell N=host1`, lalu `ip addr`, `ip route`; atau edit `labs/pNN-*/hosts.conf` dan jalankan `./scripts/lab.sh hosts NN` |
| Topologi lewat UI | `make ui` -> **Edit topologi** -> `+ Switch` / `+ Host` / `+ Link` / **Hapus pilihan** -> **Simpan** -> **Deploy**. Lab baru: tombol **Baru** |
| Topologi lewat file | Edit `topologies/bootcamp.clab.yml` (tambah node di `nodes:`, link di `links:`), lalu `make up` (memakai `--reconfigure`, container dibuat ulang dan config kembali ke kondisi pabrik). Topologi buatan UI tersimpan di `ui/topologies/*.json` |
| Kode `nv-lite` atau image | Setelah mengubah `images/` jalankan `make build` lalu `make up`; `make test` menjalankan unit test tanpa Docker |

Catatan: konfigurasi hanya hidup selama container hidup. `nv config save` menyimpan di dalam container, dan `make down` menghapusnya, jadi simpan jawaban Anda sebagai file `.nv`. Jangan `docker restart` satu node (interface lab hilang); gunakan `make up`.

### Stop
| Tujuan | Perintah |
|---|---|
| Hentikan lab bootcamp | `make down` |
| Hentikan simulator InfiniBand | `make ib-down` |
| Hentikan UC1 | `make uc UC=1 A=down` (UC2 dan UC3 memakai bootcamp: `make uc UC=2 A=down` atau `make down`) |
| Hentikan UI | Ctrl-C di terminal tempat `make ui` berjalan |
| Mulai ulang dari awal tanpa menghapus lab | `make reset` |
| Bebaskan RAM sepenuhnya | `make down && make ib-down`, lalu Quit Docker Desktop |

Cek tidak ada yang tersisa: `docker ps` (kosong berarti semua container berhenti). `make status` hanya menampilkan lab bootcamp.

## Kurikulum 116 use case (belajar terstruktur)

Untuk belajar berurutan dari pemula sampai pakar, ikuti **[labs/curriculum/README.md](labs/curriculum/README.md)**: 116 use case, 6 level (Level 6 = ECN/PFC/DCQCN dan all-reduce), mencakup seluruh materi (arsitektur NCP, GPU/MIG, storage, InfiniBand dan UFM/ibdiagnet, Cumulus/NVUE L2-L3-BGP-VXLAN-EVPN, BCM, Kubernetes/Slurm, performa, keamanan, insiden, dan capstone). Tiap use case punya Tujuan, Langkah, Solusi, Pertanyaan-Jawaban, dan sumber unit materi.

**English:** the same 116 use cases are available in English at **[labs/curriculum/en/README.md](labs/curriculum/en/README.md)**, and the web UI (`make ui`) defaults to English with an **EN/ID** button in the top bar to switch language (remembered in the browser).

| Jenis | Arti | Jumlah |
|---|---|---|
| RUN | dijalankan di lab dan **diverifikasi otomatis** | 78 |
| RUN-VRF | sama, tetapi butuh kernel dengan VRF (tidak di Docker Desktop) | 2 |
| CALC | dihitung dan diverifikasi dengan Python | 12 |
| DRILL / TEORI | latihan perintah dan desain dengan kunci jawaban; **tidak dieksekusi** karena tidak ada GPU/BCM/K8s di laptop | 24 |

```bash
make curriculum ID=54        # verifikasi satu use case (lab di-reset, solusi diterapkan, cek otomatis)
make curriculum              # semua use case yang bisa diverifikasi
python3 curriculum/engine.py list
```

## Daftar lab

| Praktik | Topik (unit materi) | Panduan | Status uji* |
|---|---|---|---|
| 01 | First steps, `nv config`, port admin-up (Day 3 U2-U4) | [labs/p01-first-steps](labs/p01-first-steps/README.md) | lulus |
| 02 | Interface L3, MTU, LLDP (U4) | [labs/p02-basic-switch](labs/p02-basic-switch/README.md) | lulus |
| 03 | VLAN-aware bridge, trunk, STP (U5, U7) | [labs/p03-vlans-trunking](labs/p03-vlans-trunking/README.md) | lulus |
| 04 | SVI + VRR anycast gateway (U9) | [labs/p04-vrr](labs/p04-vrr/README.md) | lulus |
| 04b | Bond LACP (U6) | [labs/p04b-bond-lacp](labs/p04b-bond-lacp/README.md) | lulus |
| 05 | BGP unnumbered, ECMP (U10-U13) | [labs/p05-bgp-unnumbered](labs/p05-bgp-unnumbered/README.md) | lulus |
| 06 | VXLAN + EVPN L2 VNI (U14-U15) | [labs/p06-vxlan-evpn](labs/p06-vxlan-evpn/README.md) | lulus |
| 07 | VRF + L3 VNI symmetric routing (U9, U16-U17) | [labs/p07-symmetric-routing](labs/p07-symmetric-routing/README.md) | lulus di OrbStack dan Colima; di Docker Desktop ditolak dengan pesan jelas (kernel tanpa VRF) |
| uc1 | **Use case AI:** fabric rail-optimized + failover BFD ([panduan](labs/uc1-rail-fabric/README.md)) | lulus (outage terukur 100 ms) |
| uc2 | **Use case AI:** isolasi multi-tenant dengan EVPN VNI ([panduan](labs/uc2-tenancy/README.md)) | lulus |
| uc3 | **Use case AI:** polarisasi ECMP pada elephant flow ([panduan](labs/uc3-ecmp-elephants/README.md)) | lulus |
| uc4 | **Use case AI:** operasi fabric InfiniBand, failover SM ([panduan](labs/uc4-ib-fabric-ops/README.md)) | lulus |
| rdma | Soft-RoCE: 2 host + 1 switch ([panduan](labs/rdma/README.md)) | **eksperimental, belum berhasil** (data RDMA gagal di Colima dan OrbStack) |
| ib | Simulator InfiniBand (Day 2) | [labs/ib-sim](labs/ib-sim/README.md) | lulus |

\* Diuji pada Apple M5, macOS, 2026-11-27: Docker Desktop 29.9.3 untuk 01-06 dan ib; Colima (Ubuntu 6.8) dan OrbStack (kernel 7.2) untuk semuanya termasuk 07. MLAG (U8) tidak diemulasi: hanya teori + perintahnya ada di [docs/nvue-cheatsheet.md](docs/nvue-cheatsheet.md).

## Struktur repo

```
Makefile                 perintah harian (make help)
topologies/              topologi containerlab (bootcamp.clab.yml)
labs/pNN-*/              panduan + solution/<node>.nv (perintah NVUE) + hosts.conf
images/cumulus-lite/     image switch (FRR + nv-lite) dan host; nvlite/ = kode CLI
images/ibsim/            image simulator InfiniBand (ibsim + OpenSM + infiniband-diags)
validation/verify.py     pengecekan otomatis per praktik (stdlib, via docker exec)
tests/                   unit test nv-lite (tanpa Docker): make test
scripts/                 preflight, wrapper containerlab, driver lab
docs/                    arsitektur, IP schema, nv-lite, runtime, cheatsheet, peta materi
```

## Yang TIDAK divalidasi di lab ini

Sama seperti repo referensi, batasan ditulis terang-terangan. Perilaku **control plane** (BGP, EVPN, STP, LACP, VRR, forwarding Linux) nyata; yang bergantung pada silikon atau perangkat keras tidak:

- Kinerja forwarding, PFC/DLB, congestion nyata (ECN di UC-102..104 nyata di kernel Linux, PFC/DCQCN hanya model), kecepatan link (veth, bukan 100/400G).
- MLAG (butuh `clagd` + ASIC), EVPN multihoming, hardware offload.
- NVUE asli: format output `nv show`, validasi skema penuh, `nv config apply` berbasis diff tanpa gangguan trafik (nv-lite membangun ulang konfigurasi, ada jeda singkat).
- Fitur kernel yang tidak ada di Docker Desktop: VRF (Practice 07) dan Soft-RoCE (keduanya tersedia di Colima, tetapi tidak ada lab RDMA di repo ini).
- InfiniBand: simulator hanya meniru subnet management (SM, LID, LFT, counter). Tidak ada RDMA/`ib_write_bw`, `ibping` antar-host, penegakan PKEY, `ibdiagnet`, maupun UFM.
- BCM, K8s GPU Operator, DCGM, MIG: butuh GPU/cluster nyata (hanya catatan belajar).

## Lisensi dan sumber

Kode dan dokumentasi dirilis dengan lisensi **MIT** ([LICENSE](LICENSE)); kontribusi: [CONTRIBUTING.md](CONTRIBUTING.md). Proyek ini terinspirasi oleh `ai-rocev2-lab` (raufarshad). **Bukan produk resmi NVIDIA** dan tidak berafiliasi dengan NVIDIA; NVIDIA, Cumulus Linux, NVUE, InfiniBand, dan nama produk lain adalah merek dagang pemiliknya. **Materi pelatihan NVIDIA tidak disertakan** dan tidak disalin; panduan ditulis ulang dan hanya merujuk nomor unit.
