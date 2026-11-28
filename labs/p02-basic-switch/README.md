# Practice 02: Switch basics (L3 interfaces, MTU, LLDP)

**Material:** Day 3 Unit 4, lab guide Practice 2. **Goal:** routed interfaces, the loopback, MTU, and viewing LLDP neighbors.

## Tasks
Start from `make reset`. On every switch set the loopback and the point-to-point link IPs (the table is in [docs/ip-schema.md](../../docs/ip-schema.md)). For example, leaf1:
```
nv set system hostname leaf1
nv set interface lo ip address 172.16.100.1/32
nv set interface swp1 ip address 172.16.13.1/24
nv set interface swp2 ip address 172.16.14.1/24
nv set interface swp1 link mtu 9000
nv config apply
```
Test: `ping 172.16.13.3` from leaf1 (spine3 must already be configured). See the neighbors with `lldpctl`. Try `nv set interface swp1 link state down`, apply, then put it back.

Check the result: `make solve P=02`, `make verify P=02`.

<details><summary>Questions</summary>

- *What happens with `ping -M do -s 8972 172.16.13.3` from leaf1, and with `-s 8973`?* 8972 + 28 bytes of header = 9000 passes; 8973 fails ("message too long") because the MTU of leaf1's swp1 is 9000.
- *Why should both ends of a link have the same MTU?* A packet larger than the receiver's MTU is silently dropped.
</details>
