# Practice 02: Fungsi dasar switch (interface L3, MTU, LLDP)

**Materi:** Day 3 Unit 4, lab guide Practice 2. **Tujuan:** interface routed, loopback, MTU, melihat tetangga LLDP.

## Tugas
Mulai dari `make reset`. Pada setiap switch atur loopback dan IP link point-to-point (tabel di [docs/ip-schema.md](../../docs/ip-schema.md)), contoh leaf1:
```
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1 ip address 172.16.13.1/24
nv set interface swp2 ip address 172.16.14.1/24
nv set interface swp1 link mtu 9000
nv config apply
```
Uji: `ping 172.16.13.3` dari leaf1 (spine3 harus sudah dikonfigurasi). Lihat tetangga: `lldpctl`. Coba `nv set interface swp1 link state down`, apply, lalu kembalikan.

Cek hasil: `make solve P=02`, `make verify P=02`.

<details><summary>Pertanyaan</summary>

- *Apa yang terjadi pada `ping -M do -s 8972 172.16.13.3` dari leaf1 dan pada `-s 8973`?* 8972 + 28 byte header = 9000 lolos; 8973 gagal ("message too long") karena MTU swp1 leaf1 = 9000.
- *Mengapa MTU dua ujung link sebaiknya sama?* Paket yang lebih besar dari MTU penerima dibuang diam-diam.
</details>
