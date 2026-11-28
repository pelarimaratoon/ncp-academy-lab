# UC-059: Observing BUM flooding in VXLAN

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | VXLAN |
| Source material | Day 4 U14 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:17, 24.5 s) |

## Goal

Capture UDP 4789 traffic and understand the encapsulation.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make solve P=06`.
2. On leaf1: `tcpdump -ni any udp port 4789` while pinging host1-host3.
3. Look at the VXLAN packets with VNI 10.

## Solution

```bash
# Base configuration: labs/p06-vxlan-evpn/solution/<node>.nv (example: leaf1). Apply with: make solve P=06
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set interface swp8 bridge domain br_default access 10
nv set interface swp9 bridge domain br_default access 20
nv set bridge domain br_default vlan 10,20
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 10 vni 10
nv set bridge domain br_default vlan 20 vni 20
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
```

## Automatic verification

```bash
make curriculum ID=59
```

Checks:

- VXLAN packets are visible in the underlay

## Questions and answers

<details><summary>Which UDP port does VXLAN use?</summary>

4789 (IANA).
</details>
