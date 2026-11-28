# UC2: Isolasi multi-tenant GPU cloud dengan EVPN VNI

**Skenario:** dua tenant memakai **subnet yang sama** (192.168.1.0/24) di satu fabric. Tenant A = VLAN 100 / VNI 5100, tenant B = VLAN 200 / VNI 5200. Isolasi L2 antar-tenant dijamin VNI, bukan alamat IP.

| Host | Tenant | IP |
|---|---|---|
| host1 (leaf1 swp8), host3 (leaf2 swp8) | A | 192.168.1.11, .13 |
| host2 (leaf1 swp9), host4 (leaf2 swp9) | B | 192.168.1.12, .14 |

## Jalankan (butuh `make up`)
```bash
make uc UC=2 A=up
make verify P=uc2
make uc UC=2 A=down      # kembali ke kondisi pabrik
```

## Eksperimen
1. `docker exec clab-ncp-bootcamp-host1 ping 192.168.1.13` (tenant sama: berhasil) dan `... 192.168.1.14` (tenant lain: gagal, padahal satu subnet).
2. Lihat tabel MAC per VNI: `docker exec clab-ncp-bootcamp-leaf1 bridge fdb show br br_default | grep vxlan` (MAC host3 hanya di `vxlan5100`).
3. **Salah konfigurasi:** pindahkan host4 ke tenant A: di leaf2 `nv set interface swp9 bridge domain br_default access 100` lalu `nv config apply`; host4 kini bisa dicapai host1 (bukti bahwa kontrol akses ada di konfigurasi port, jadi perlu otomasi dan audit).
4. Lihat route EVPN: `vtysh -c "show bgp l2vpn evpn route type macip"` (Type-2 per MAC, RT otomatis per VNI).

## Batas
Isolasi di sini L2 (VNI). Routing antar-tenant yang terisolasi memakai VRF + L3 VNI (Practice 07) dan membutuhkan kernel dengan VRF.
