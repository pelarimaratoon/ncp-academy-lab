# Lab RDMA (Soft-RoCE): EKSPERIMENTAL, belum berhasil

> **Status jujur:** lab ini membuat perangkat RDMA software (`rdma_rxe`) di dua host, tetapi **transfer data RDMA (`ib_write_bw`) belum berhasil di runtime mana pun yang saya uji**. Bagian yang bekerja: modul termuat, perangkat `rxe` terbentuk di tiap host, GID RoCEv2 muncul, ping IP antar-host lewat switch. Bagian yang gagal ada di tabel temuan. Jangan memakainya untuk mengukur apa pun; gunakan sebagai bahan eksplorasi/debug.

## Topologi
```
rdma1 (172.16.50.1) --- swp1 [leaf1, VLAN 50] swp2 --- rdma2 (172.16.50.2)      MTU host 9000
```
Host memakai image Ubuntu (`ncp-lab/rdma-host`, berisi `perftest`, `rdma-core`, `ibverbs-utils`) karena Alpine tidak punya `perftest`.

## Cara menjalankan
Prasyarat: runtime dengan modul `rdma_rxe` (Docker Desktop tidak punya; lihat `make preflight` baris `rdma-rxe`).

Colima (setelah `modprobe rdma_rxe`, lihat [docs/runtime.md](../../docs/runtime.md)) atau OrbStack:
```bash
export DOCKER_CONTEXT=colima-ncp      # atau orbstack
make rdma-up                           # deploy, atur switch, buat perangkat rxe di tiap host
docker exec clab-ncp-rdma-rdma1 rdma link show
docker exec clab-ncp-rdma-rdma1 ibv_devices
make rdma-test                         # ib_write_bw dan ib_write_lat dari rdma2 ke rdma1
make rdma-down
```

## Temuan uji (2026-11-27, Apple M5)

| Runtime | Hasil |
|---|---|
| Docker Desktop | tidak ada modul `rdma_rxe` |
| Colima (Ubuntu 6.8) | perangkat terbentuk, GID RoCEv2 ada, `rdma link` ACTIVE; `ib_write_bw` gagal (`Failed status 5`, WR flushed) dan tidak ada paket UDP 4791 terlihat di `eth1`. Tes yang sama langsung di VM (dua netns + veth, tanpa container) juga gagal, jadi penyebabnya ada di kernel rxe VM, bukan di lab ini. Menonaktifkan checksum offload dan memakai `-m 1024`/MTU 9000 tidak membantu. Mode `rdma system set netns exclusive` membuat perangkat tidak terlihat di container; `rdma dev set ... netns` tidak didukung rxe |
| OrbStack (7.2) | perangkat terbentuk; membuka `/dev/infiniband/uverbsN` ditolak (`Operation not permitted`, kemungkinan device cgroup), sehingga `ib_write_bw` berhenti di "Couldn't get context" |

## Ide lanjutan
- Coba kernel/VM lain (mis. VM Ubuntu penuh dengan paket `linux-modules-extra` terbaru) dan jalankan tes dua-netns langsung sebelum memakai container.
- Untuk RDMA nyata gunakan HGX/ConnectX; Soft-RoCE tidak merepresentasikan kinerja maupun PFC/ECN/DCQCN.
