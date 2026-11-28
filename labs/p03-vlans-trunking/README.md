# Practice 03: VLAN, trunk, dan STP

**Materi:** Day 3 Unit 5 dan 7. **Tujuan:** bridge VLAN-aware `br_default`, access/trunk port, STP.

Semua switch (termasuk spine) menjadi bridge L2: leaf-spine membentuk loop, jadi STP harus memutusnya.

## Tugas (mulai `make reset`)
Leaf1 (leaf2 sama; spine hanya trunk):
```
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv config apply
```
Spine3 dijadikan root: `nv set bridge domain br_default stp priority 4096`.
Host: gunakan `./scripts/lab.sh hosts 03` (host1/3 di VLAN 2, host2/4 di VLAN 3).

Periksa: `bridge vlan show`, `bridge link` (cari `state blocking`), `cat /sys/class/net/br_default/bridge/root_id`. Ping host1 -> host3 (172.16.2.3) dan host2 -> host4 (172.16.3.4). Tunggu ~10 detik setelah apply (STP).

Cek hasil: `make solve P=03`, `make verify P=03`.

<details><summary>Pertanyaan</summary>

- *Mengapa ada port yang blocking?* Empat switch membentuk cincin L2; STP memblokir satu port agar tidak ada loop.
- *Mengapa host1 tidak bisa ping host2?* Beda VLAN dan beda subnet; perlu routing (Practice 04).
- *Catatan nv-lite:* STP di sini adalah STP kernel dengan timer cepat, bukan RSTP dari `mstpd`.
</details>
