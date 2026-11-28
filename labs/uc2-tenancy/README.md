# UC2: GPU cloud multi-tenant isolation with EVPN VNIs

**Scenario:** two tenants use the **same subnet** (192.168.1.0/24) on one fabric. Tenant A = VLAN 100 / VNI 5100, tenant B = VLAN 200 / VNI 5200. L2 isolation between tenants is guaranteed by the VNI, not by IP addresses.

| Host | Tenant | IP |
|---|---|---|
| host1 (leaf1 swp8), host3 (leaf2 swp8) | A | 192.168.1.11, .13 |
| host2 (leaf1 swp9), host4 (leaf2 swp9) | B | 192.168.1.12, .14 |

## Run (needs `make up`)
```bash
make uc UC=2 A=up
make verify P=uc2
make uc UC=2 A=down      # back to the factory state
```

## Experiments
1. `docker exec clab-ncp-bootcamp-host1 ping 192.168.1.13` (same tenant: works) and `... 192.168.1.14` (other tenant: fails, even though it is the same subnet).
2. See the MAC table per VNI: `docker exec clab-ncp-bootcamp-leaf1 bridge fdb show br br_default | grep vxlan` (host3's MAC appears only on `vxlan5100`).
3. **A misconfiguration:** move host4 to tenant A: on leaf2 run `nv set interface swp9 bridge domain br_default access 100` then `nv config apply`; host4 is now reachable from host1 (proof that access control lives in the port configuration, so it needs automation and audit).
4. See the EVPN routes: `vtysh -c "show bgp l2vpn evpn route type macip"` (Type-2 per MAC, with automatic RTs per VNI).

## Limits
The isolation here is L2 (VNI). Isolated inter-tenant routing uses a VRF + L3 VNI (Practice 07) and needs a kernel with VRF.
