# Practice 03: VLANs, trunks, and STP

**Material:** Day 3 Units 5 and 7. **Goal:** the VLAN-aware bridge `br_default`, access and trunk ports, STP.

All the switches (including the spines) become L2 bridges: leaf-spine forms a loop, so STP has to break it.

## Tasks (start with `make reset`)
Leaf1 (leaf2 is the same; the spines are trunks only):
```
nv set bridge domain br_default vlan 2-3
nv set interface swp1-2 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv config apply
```
Make spine3 the root: `nv set bridge domain br_default stp priority 4096`.
Hosts: use `./scripts/lab.sh hosts 03` (host1/3 in VLAN 2, host2/4 in VLAN 3).

Check: `bridge vlan show`, `bridge link` (look for `state blocking`), `cat /sys/class/net/br_default/bridge/root_id`. Ping host1 -> host3 (172.16.2.3) and host2 -> host4 (172.16.3.4). Wait about 10 seconds after apply (STP).

Check the result: `make solve P=03`, `make verify P=03`.

<details><summary>Questions</summary>

- *Why is there a blocking port?* The four switches form an L2 ring; STP blocks one port so there is no loop.
- *Why can host1 not ping host2?* They are in different VLANs and different subnets; routing is needed (Practice 04).
- *nv-lite note:* STP here is the kernel's STP with fast timers, not the RSTP from `mstpd`.
</details>
