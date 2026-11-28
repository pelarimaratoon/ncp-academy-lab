# UC1: Fabric Ethernet rail-optimized untuk GPU server + failover

**Skenario:** 4 GPU server, masing-masing 4 NIC. NIC ke-N tiap server terhubung ke **leaf rail N**; semua leaf terhubung ke 2 spine. Pola ini dipakai cluster training agar trafik NCCL "rail-aligned" (NIC1 antar-server) cukup satu hop leaf, sedangkan lintas-rail melewati spine.

```
        spine1            spine2            ASN 65000 (dipakai bersama)
     /  |   |  \       /  |   |  \
 leaf1 leaf2 leaf3 leaf4   (rail 1..4, ASN 65001-65004, BGP unnumbered + BFD)
   |     |     |     |
  gpuS eth1..eth4  -> 10.<rail>.<server>.1/31 (MTU 9000), leaf swpS = 10.<rail>.<server>.0/31
```

## Jalankan
```bash
make uc UC=1 A=up        # deploy topologi baru (6 switch + 4 server), terapkan config, atur server
make verify P=uc1        # cek otomatis + ukur failover
make uc UC=1 A=down
```
Topologinya juga muncul di UI (`make ui`, pilih `ncp-uc1`).

## Eksperimen
1. **Rail-local vs lintas-rail:** `docker exec clab-ncp-uc1-gpu1 traceroute -n -s 10.1.1.1 10.1.2.1` (satu hop: leaf1) lalu `... 10.2.2.1` (leaf1, spine, leaf2). Setiap NIC punya tabel routing sendiri (`ip rule`), sehingga paket keluar dari NIC sesuai alamat sumbernya.
2. **ECMP:** `docker exec -it clab-ncp-uc1-leaf1 vtysh -c "show ip route 10.2.2.0/31"` (dua next hop link-local, satu per spine).
3. **Failover:** `python3 validation/usecases.py uc1-failover` mematikan uplink yang sedang dipakai saat ping tiap 50 ms berjalan, lalu melaporkan outage. Hasil uji: sekitar 100 ms (2 dari 400 paket).
4. **Tanpa BFD:** hapus `bfd enable on` di salah satu leaf, apply, ulangi eksperimen 3: outage kini ditentukan timer BGP (hold 9 s di `frr defaults datacenter`).

## Yang dipelajari
- Kenapa AI fabric memakai eBGP + ECMP tanpa L2 stretch dan kenapa konvergensi sub-detik penting (job training berhenti saat collective macet).
- Yang **tidak** divalidasi: PFC/ECN/DCQCN, kecepatan 400G, kebijakan hash ASIC (di sini hash kernel Linux).
