# UC-090: Drill: disiplin benchmark (NUMA, isolasi core, hugepages)

| | |
|---|---|
| Level | 4 - Lanjut |
| Area | Performa |
| Sumber materi | Day 5 Basic Performance Training |
| Jenis | DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi) |
| Estimasi | 30 menit |
| Status uji | tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja) |

## Tujuan

Menyiapkan lingkungan benchmark agar hasil mendekati line rate (tidak dijalankan: tidak ada NIC/GPU).

## Langkah

1. Pilih core di NUMA yang sama dengan NIC.
2. Isolasi core dari scheduler OS.
3. Alokasikan hugepages untuk mengurangi overhead memori.

## Drill (kunci jawaban)

```bash
taskset -c 10 ib_write_bw -d mlx5_2 ...
```
Mengikat proses ke core 10 di NUMA 0 (NIC CX7 berada di NUMA 0: core 0-51,104-155).

```bash
grubby --update-kernel=ALL --args="isolcpus=20-30,40-45 nohz_full=20-30,40-45 rcu_nocbs=20-30,40-45"
```
Mengeluarkan core dari scheduling umum agar penuh untuk benchmark.

```bash
grubby --update-kernel=ALL --args="default_hugepagesz=1G hugepagesz=1G hugepages=80"
```
Memesan 80 hugepage 1 GB: alokasi memori blok besar, mengurangi page table entry.

```bash
dmidecode | grep -i 'Configured Mem'
```
Memeriksa DIMM dan kecepatan: uji TCP sangat membutuhkan bandwidth memori.

## Pertanyaan dan jawaban

<details><summary>Mengapa NUMA penting?</summary>

Akses memori/NIC lintas NUMA lebih lambat; ikat proses ke NUMA tempat NIC terpasang.
</details>

<details><summary>Kapan benchmark dibatasi CPU?</summary>

TCP, message rate, dan RDMA bandwidth ukuran sedang: CPU melakukan banyak kerja per paket.
</details>
