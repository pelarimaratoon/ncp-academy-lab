# UC-094: Incident: tenant leak, detection and repair

| | |
|---|---|
| Level | 5 - Expert |
| Area | Incidents |
| Source material | UC2 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 35 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 32.2 s) |

## Goal

Detect the wrong-VLAN port through an audit and restore isolation.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Symptom: tenant B sees tenant A hosts.
2. Audit: `bridge vlan show dev swp9` on leaf2 shows VLAN 100 (it should be 200).
3. Fix: `nv set interface swp9 bridge domain br_default access 200`, apply.
4. Repeat the negative test.

## Solution

```bash
# Base configuration: labs/uc2-tenancy/solution/<node>.nv (example: leaf1). Apply with: make uc UC=2 A=up
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1-2
nv set router bgp autonomous-system 65101
nv set router bgp router-id 172.16.100.1
nv set vrf default router bgp neighbor swp1 remote-as external
nv set vrf default router bgp neighbor swp2 remote-as external
nv set vrf default router bgp address-family ipv4-unicast network 172.16.100.1/32
nv set evpn enable on
nv set vrf default router bgp address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp1 address-family l2vpn-evpn enable on
nv set vrf default router bgp neighbor swp2 address-family l2vpn-evpn enable on
nv set interface swp8 bridge domain br_default access 100
nv set interface swp9 bridge domain br_default access 200
nv set bridge domain br_default vlan 100,200
nv set nve vxlan source address 172.16.100.1
nv set bridge domain br_default vlan 100 vni 5100
nv set bridge domain br_default vlan 200 vni 5200
```

## Automatic verification

```bash
make curriculum ID=94
```

Checks:

- the audit finds swp9 in VLAN 100 (wrong)
- the leak is proven
- isolation is restored after the fix

## Questions and answers

<details><summary>Lesson for the process?</summary>

Manual changes without validation trigger incidents; add automatic negative tests to the change pipeline.
</details>
