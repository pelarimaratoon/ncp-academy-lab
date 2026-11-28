# UC-116: Drill benchmark compute: nccl-tests, ib_write_bw, dcgmi

| | |
|---|---|
| Level | 6 - Spesialis |
| Area | Komputasi terdistribusi |
| Sumber materi | Day 1 U1, Day 2 hands-on, performa |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 30 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menghafal perintah validasi cluster GPU (tidak dijalankan: butuh GPU/NIC asli).

## Langkah

1. Tuliskan perintah menjalankan all-reduce 8 GPU.
2. Tuliskan perintah mengukur bandwidth NIC.
3. Tuliskan perintah diagnostik GPU.

## Drill (kunci jawaban)

```bash
./build/all_reduce_perf -b 8 -e 8G -f 2 -g 8
```
nccl-tests: ukuran 8 B sampai 8 GiB, faktor 2, 8 GPU; lihat kolom busbw.

```bash
mpirun -np 16 -H n1:8,n2:8 ./build/all_reduce_perf -b 1G -e 8G -f 2 -g 1
```
Dua node, 16 rank (satu GPU per rank); hasil melewati fabric Ethernet/IB.

```bash
ib_write_bw -d mlx5_0 -a --report_gbits   # server; lalu dari client: ib_write_bw -d mlx5_0 <server>
```
Mengukur bandwidth RDMA Write pada satu NIC; harus mendekati line rate.

```bash
dcgmi diag -r 3
nvidia-smi topo -m
```
Diagnostik GPU level 3 dan matriks topologi (NVLink/PCIe/NUMA).

```bash
NCCL_DEBUG=INFO NCCL_IB_HCA=mlx5 NCCL_SOCKET_IFNAME=eth0 ./all_reduce_perf ...
```
Variabel lingkungan untuk melihat transport yang dipakai NCCL dan memilih NIC.

## Pertanyaan dan jawaban

<details><summary>Urutan validasi yang benar?</summary>

Diagnostik GPU, benchmark NIC (ib_write_bw), lalu NCCL satu node, lalu multi-node; jangan memulai dari job training.
</details>
