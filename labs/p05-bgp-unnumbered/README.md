# Practice 05: BGP unnumbered

**Material:** Day 4 Units 10-13, lab guide Practice 5. **Goal:** eBGP with no addresses on the links (next hop = IPv6 link-local), ECMP, and advertising prefixes.

ASNs: spine3/4 = 65100, leaf1 = 65101, leaf2 = 65102.

## Tasks (start with `make reset`)
Leaf1 (leaf2: ASN 65102, loopback .2, prefixes 28/29):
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
Spines: ASN 65100, two neighbors on `swp1-2`, loopback only. Hosts: `./scripts/lab.sh hosts 05`.

Check: `vtysh -c "show bgp summary"`, `vtysh -c "show ip route bgp"` (two next hops = ECMP), and `ping`/`traceroute` host1 -> host3.

Check the result: `make solve P=05`, `make verify P=05`.

<details><summary>Questions</summary>

- *Why can spine3 not ping spine4's loopback?* Both are ASN 65100. A leaf passes spine4's loopback route to spine3 with an AS-path containing 65100; spine3 rejects it (AS-path loop). The leaves can still reach both. Fix: a different ASN per spine, or `allowas-in`.
- *What is the next hop in the route table?* The neighbor's IPv6 link-local address (RFC 5549: an IPv4 prefix with an IPv6 next hop).
- *What does nv-lite add to FRR?* `no bgp ebgp-requires-policy`, `maximum-paths 64`, and `bgp bestpath as-path multipath-relax`.
</details>
