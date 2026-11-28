# Runtime: Docker Desktop, kernel, dan VRF

Semua node lab adalah container Linux, jadi **kernel VM container** menentukan fitur apa yang tersedia. `make preflight` mengujinya dengan membuat setiap tipe interface di container sekali-pakai.

## Hasil uji pada Docker Desktop (Apple M5, kernel 7.0.14-linuxkit)

| Fitur kernel | Hasil | Dipakai oleh |
|---|---|---|
| veth, bridge VLAN-aware, VLAN per port, STP kernel | ada | semua praktik |
| SVI (802.1Q di atas bridge), macvlan (VRR) | ada | 04, 07 |
| bond 802.3ad (LACP), negosiasi LACP antar-bond | ada | 04b |
| VXLAN (per-VNI dan single-device `external vnifilter`) | ada | 06 |
| **VRF (`ip link add ... type vrf`)** | **tidak ada** (`Unknown device type`) | Unit 9 (VRF), Practice 07 (L3 VNI) |
| Soft-RoCE (`rdma_rxe`) | tidak ada | lab RDMA (tidak disertakan) |

Akibatnya Practice 01-06 dan simulator InfiniBand berjalan penuh di Docker Desktop, sedangkan Practice 07 tidak. `nv config apply` akan menolak konfigurasi ber-VRF dengan pesan yang menjelaskan sebabnya, bukan gagal diam-diam.

## Perbandingan runtime (hasil uji nyata, Apple M5)

| Runtime | Kernel | Practice 01-06 + ib | Practice 07 (VRF) | Soft-RoCE |
|---|---|---|---|---|
| Docker Desktop 29.9 | 7.0.14-linuxkit | lulus | ditolak (tanpa VRF) | tidak ada modul |
| **OrbStack** (rekomendasi) | 7.2.12-orbstack | lulus | **lulus, tanpa langkah tambahan** | perangkat terbentuk; `uverbs` ditolak |
| Colima (Ubuntu 6.8) | 6.8.0-117-generic | lulus | lulus setelah `modprobe vrf` | perangkat terbentuk; data gagal |

Lisensi: OrbStack gratis untuk pemakaian pribadi, cek ketentuan untuk pemakaian kantor; Colima berlisensi MIT.
Instalasi OrbStack: `brew install --cask orbstack`, buka aplikasinya sekali, lalu `export DOCKER_CONTEXT=orbstack`.

## Membuka Practice 07 di Colima (teruji)

Perlu VM dengan kernel Linux penuh. Urutan yang sudah diuji pada Apple M5 (2026-11-27), berdampingan dengan Docker Desktop:

```bash
brew install colima
colima start ncp --cpu 4 --memory 6 --disk 30 --vm-type vz --runtime docker
# Kernel Ubuntu memuat VRF dan Soft-RoCE dari paket modul tambahan:
colima ssh -p ncp -- sudo apt-get install -y linux-modules-extra-$(colima ssh -p ncp -- uname -r)
colima ssh -p ncp -- sudo modprobe vrf rdma_rxe
export DOCKER_CONTEXT=colima-ncp     # semua `make` memakai context ini
make build && make preflight          # vrf, vxlan-l3vni, rdma-rxe harus OK
make up && make solve P=07 && make verify P=07
```

Catatan: modul `vrf` ada di `linux-modules-extra` dan tidak otomatis dimuat; setelah VM di-restart ulang `modprobe vrf` (atau tambahkan ke `/etc/modules-load.d/`). Image harus di-build ulang karena Colima punya daemon Docker sendiri; tarikan pertama (containerlab ~ ratusan MB) bisa lama.
Hasil: Practice 01-07 dan simulator InfiniBand semuanya lulus di Colima. OrbStack belum diuji.

## Mengapa containerlab dijalankan di dalam container

`scripts/clab.sh` memakai image resmi `ghcr.io/srl-labs/clab` (multi-arch) dengan akses ke Docker socket, sehingga di macOS hanya Docker yang perlu dipasang. Pesan `failed to create hosts file: open /etc/hosts: permission denied` saat deploy/destroy tidak berbahaya: itu hanya soal menambah nama node ke `/etc/hosts`. Akses node memakai `make shell N=<node>`.

## Ukuran

Satu lab bootcamp (4 switch + 4 host) memakai sekitar 120 MiB RAM (terukur dengan `docker stats`). Image switch dan host masing-masing 336 MB (berbagi layer FRR 309 MB).
