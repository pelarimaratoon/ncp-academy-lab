# Practice 04: SVI dan VRR (anycast gateway)

**Materi:** Day 3 Unit 8 (bagian VRR), Day 4 Unit 9. Di lab guide praktik ini memakai MLAG; MLAG tidak diemulasi, jadi fokus pada **VRR**.

## Tugas
Tambahkan ke konfigurasi Practice 03 di leaf1 (leaf2 memakai .253):
```
nv set router vrr enable on
nv set interface vlan2 ip address 172.16.2.252/24
nv set interface vlan2 ip vrr address 172.16.2.254/24
nv set interface vlan2 ip vrr mac-address 00:00:5e:00:01:02
nv set interface vlan2 ip vrr state up
# ulangi untuk vlan3 (.252, VRR .254, MAC ...:03)
nv config apply
```
Host mendapat gateway .254: `./scripts/lab.sh hosts 04`.

Uji dari host1: `ping 172.16.2.254`, lalu `ip neigh show 172.16.2.254` (MAC harus MAC VRR), `ping 172.16.3.2` (lintas VLAN, di-route oleh leaf).

Cek hasil: `make solve P=04`, `make verify P=04`.

<details><summary>Pertanyaan</summary>

- *Mengapa kedua leaf boleh punya IP dan MAC virtual yang sama?* VRR adalah gateway aktif-aktif: tiap leaf menjawab ARP untuk .254 dengan MAC yang sama; host tidak peduli leaf mana yang menjawab.
- *Mengapa SVI tiap leaf tetap punya alamat unik (.252/.253)?* Untuk komunikasi/routing leaf itu sendiri dan sumber paket yang di-route.
- *Apa yang dilakukan nv-lite?* Membuat macvlan `vlan2-v0` (mode private) dengan MAC virtual dan `arp_ignore=1` pada SVI.
</details>
