# Practice 04b: Bond LACP

**Materi:** Day 3 Unit 6. Dua leaf dihubungkan dengan dua link (swp5-6) yang digabung menjadi satu bond LACP yang membawa VLAN 2-3.

## Tugas (mulai `make reset`)
Di leaf1 dan leaf2:
```
nv set bridge domain br_default vlan 2-3
nv set interface bond56 bond member swp5-6
nv set interface bond56 bond mode lacp
nv set interface bond56 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv config apply
```
Periksa: `cat /proc/net/bonding/bond56` (cari `Partner Mac Address` selain 00:..:00 dan dua slave `up`), `ip -br link show bond56`. Host: `./scripts/lab.sh hosts 04b`, ping host1 -> host3.
Eksperimen: `ip link set swp5 down` di leaf1, ping tetap lewat swp6. Coba `bond mode static` di satu sisi saja.

Cek hasil: `make solve P=04b`, `make verify P=04b`.

<details><summary>Pertanyaan</summary>

- *Apa beda mode lacp dan static?* LACP bernegosiasi (mendeteksi salah kabel/ujung tidak mendukung); static langsung mengirim trafik tanpa negosiasi.
- *Mengapa kedua sisi harus sama?* Satu sisi LACP dan sisi lain static: tidak ada Partner MAC, bond tidak membentuk aggregator.
</details>
