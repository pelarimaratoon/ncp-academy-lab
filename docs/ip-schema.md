# IP addressing and numbering

The values follow the NVUE lab guide in the material (Practices 5-7), so the answers in the guides match what you see.

## ASNs and loopbacks

| Node | ASN | Loopback (router-id, VTEP) |
|---|---|---|
| spine3 | 65100 (shared with spine4) | 172.16.100.3/32 |
| spine4 | 65100 | 172.16.100.4/32 |
| leaf1 | 65101 | 172.16.100.1/32 |
| leaf2 | 65102 | 172.16.100.2/32 |

The spines share an ASN (transit only) and every leaf has its own ASN: eBGP everywhere, with ECMP to both spines and no iBGP or route reflector. The underlay uses **BGP unnumbered** (`neighbor swpN interface remote-as external`), so the leaf-spine links carry no IP addresses.

## Cabling

| Link | End A | End B |
|---|---|---|
| leaf-spine | leaf1:swp1 | spine3:swp1 |
| | leaf1:swp2 | spine4:swp1 |
| | leaf2:swp1 | spine3:swp2 |
| | leaf2:swp2 | spine4:swp2 |
| spine-spine | spine3:swp3-4 | spine4:swp3-4 |
| leaf-leaf | leaf1:swp5-6 | leaf2:swp5-6 |
| host | leaf1:swp8 / swp9 | host1:eth2 / host2:eth2 |
| | leaf2:swp8 / swp9 | host3:eth2 / host4:eth2 |
| management | containerlab `eth0`, subnet 172.20.20.0/24 | |

## Per practice

| Practice | Addresses |
|---|---|
| 01 | hosts 172.16.1.1-4/24 (no shared network yet; just check that the ports are up) |
| 02 | L3 links: leaf1-spine3 172.16.13.0/24 (.1/.3), leaf1-spine4 172.16.14.0/24 (.1/.4), leaf2-spine3 172.16.23.0/24 (.2/.3), leaf2-spine4 172.16.24.0/24 (.2/.4) |
| 03 | VLAN 2 = 172.16.2.0/24 (host1 .1, host3 .3); VLAN 3 = 172.16.3.0/24 (host2 .2, host4 .4) |
| 04 | SVI leaf1 .252, leaf2 .253, VRR .254 in VLANs 2 and 3; VRR MAC 00:00:5e:00:01:02 / :03 |
| 05 | host1 172.16.18.2, host2 172.16.19.2 (gateway .1 on leaf1); host3 172.16.28.2, host4 172.16.29.2 (leaf2); route 172.16.0.0/16 via the gateway |
| 06 | VNI 10 = VLAN 10 (leaf1) / VLAN 100 (leaf2), subnet 172.16.10.0/24 (host1 .18, host3 .28); VNI 20 = VLAN 20 / VLAN 200, subnet 172.16.20.0/24 (host2 .19, host4 .29) |
| 07 | VRF NVIDIA, L3 VNI 4001; SVI leaf1 vlan10 .252, leaf2 vlan200 .253; VRR .254 (MAC 00:00:00:00:00:0A / 0B) |

## Conventions

- Switch interfaces use the name `swpN` (the container interface names are set directly by containerlab).
- MTU: swp 9216, VXLAN 9166 (50 bytes of overhead). Hosts default to 1500; set 9000 for jumbo tests.
- VRF routing tables start automatically at 1001 (`vrf_tables` in `render_linux.py`).
