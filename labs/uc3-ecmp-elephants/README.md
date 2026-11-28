# UC3: Polarisasi ECMP pada elephant flow

**Skenario:** trafik training berupa sedikit aliran besar. Jika switch me-hash hanya berdasarkan IP sumber/tujuan (L3), 16 aliran antara dua server mendarat di **satu** uplink; jika me-hash 5-tuple (L4, port ikut), aliran tersebar. Lab mengukur byte per uplink leaf1.

## Jalankan (butuh `make up && make solve P=05`)
```bash
make uc UC=3 A=run       # atau: make verify P=uc3
```
Contoh hasil terukur (4 detik, 16 aliran iperf3 host1 -> host3):

| Hash policy | swp1 | swp2 |
|---|---|---|
| L3 (src/dst IP) | 0.0% | 100.0% |
| L4 (5-tuple) | 49-65% | 35-51% |

## Eksperimen
1. Ubah jumlah aliran di `validation/usecases.py` (`flows=`): dengan 2 aliran, kemungkinan keduanya jatuh di jalur yang sama tinggi.
2. Di leaf1: `sysctl net.ipv4.fib_multipath_hash_policy` (0 = L3, 1 = L4). nv-lite menyetelnya ke 1.
3. Hubungkan dengan fitur produk AI fabric seperti flowlet/dynamic load balancing atau packet spraying: itu jawaban atas polarisasi ini.

## Catatan MTU
Link containerlab memberi host MTU 9500, lebih besar dari port switch (9216), sehingga TCP gagal (segmen terlalu besar dibuang). Skrip lab mengatur `eth2` ke 1500 (bootcamp) dan 9000 (UC1). Ini contoh nyata kegagalan akibat MTU tidak konsisten.
