# Practice 05: BGP unnumbered

**Materi:** Day 4 Unit 10-13, lab guide Practice 5. **Tujuan:** eBGP tanpa alamat di link (next hop = IPv6 link-local), ECMP, advertise prefix.

ASN: spine3/4 = 65100, leaf1 = 65101, leaf2 = 65102.

## Tugas (mulai `make reset`)
Leaf1 (leaf2: ASN 65102, loopback .2, prefix 28/29):
```
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 ip address 172.16.18.1/24
nv set interface swp9 ip address 172.16.19.1/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.18.0/24
nv set vrf default router bgp address-family ipv4-unicast network 172.16.19.0/24
nv config apply
```
Spine: ASN 65100, `swp1-2` dua neighbor, loopback saja. Host: `./scripts/lab.sh hosts 05`.

Periksa: `vtysh -c "show bgp summary"`, `vtysh -c "show ip route bgp"` (dua next hop = ECMP), `ping`/`traceroute` host1 -> host3.

Cek hasil: `make solve P=05`, `make verify P=05`.

<details><summary>Pertanyaan</summary>

- *Mengapa spine3 tidak bisa ping loopback spine4?* Keduanya ASN 65100. Leaf meneruskan rute loopback spine4 ke spine3 dengan AS-path berisi 65100; spine3 menolaknya (AS-path loop). Leaf tetap bisa menjangkau keduanya. Solusi: ASN berbeda per spine atau `allowas-in`.
- *Apa next hop di tabel rute?* Alamat IPv6 link-local tetangga (RFC 5549: IPv4 prefix dengan next hop IPv6).
- *Apa yang ditambahkan nv-lite di FRR?* `no bgp ebgp-requires-policy`, `maximum-paths 64`, `bgp bestpath as-path multipath-relax`.
</details>
