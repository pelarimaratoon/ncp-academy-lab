# Practice 04b: LACP bond

**Material:** Day 3 Unit 6. Two leaves are connected with two links (swp5-6) that are combined into one LACP bond carrying VLANs 2-3.

## Tasks (start with `make reset`)
On leaf1 and leaf2:
```
nv set bridge domain br_default vlan 2-3
nv set interface bond56 bond member swp5-6
nv set interface bond56 bond mode lacp
nv set interface bond56 bridge domain br_default
nv set interface swp8 bridge domain br_default access 2
nv set interface swp9 bridge domain br_default access 3
nv config apply
```
Check: `cat /proc/net/bonding/bond56` (look for a `Partner Mac Address` other than 00:..:00 and two slaves that are `up`), `ip -br link show bond56`. Hosts: `./scripts/lab.sh hosts 04b`, then ping host1 -> host3.
Experiment: `ip link set swp5 down` on leaf1; the ping continues over swp6. Try `bond mode static` on one side only.

Check the result: `make solve P=04b`, `make verify P=04b`.

<details><summary>Questions</summary>

- *What is the difference between lacp and static mode?* LACP negotiates (it detects miscabling or an end that does not support it); static sends traffic right away with no negotiation.
- *Why must both sides match?* With LACP on one side and static on the other there is no Partner MAC, and the bond does not form an aggregator.
</details>
