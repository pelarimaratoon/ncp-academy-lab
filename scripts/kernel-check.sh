#!/bin/sh
# kernel-check.sh -- runs INSIDE a privileged Alpine container (see scripts/preflight.sh).
#
# Verifies that the Linux kernel of your container VM (Docker Desktop / OrbStack / Colima)
# can create every link type the labs need. Nothing here touches your Mac or the VM:
# all devices live in this throw-away container's own network namespace.
#
# Output: one line per check ->  PASS|FAIL|WARN <id> <description> [-- <reason>]
#   FAIL = a lab cannot work.   WARN = an optional feature is unavailable.
set -u

REQUIRED_FAIL=0

try() { # try <id> <description> <required|optional> <cmd...>
  id="$1"; desc="$2"; level="$3"; shift 3
  if out=$("$@" 2>&1); then
    echo "PASS $id $desc"
  else
    msg=$(printf '%s' "$out" | head -n 1 | tr -s ' ' | cut -c1-100)
    if [ "$level" = required ]; then
      echo "FAIL $id $desc -- $msg"
      REQUIRED_FAIL=$((REQUIRED_FAIL + 1))
    else
      echo "WARN $id $desc -- $msg"
    fi
  fi
}

echo "INFO kernel $(uname -r) $(uname -m)"

# The lab images already ship iproute2 (+rdma); only fall back to the network if they are missing.
if ! command -v rdma >/dev/null 2>&1; then
  apk add --no-cache iproute2 iproute2-rdma >/dev/null 2>&1 || { echo "FAIL tooling iproute2 missing and no internet"; exit 3; }
fi

ip link add d0 type dummy
ip link add d1 type dummy
ip link add d2 type dummy
ip addr add 10.255.255.1/32 dev lo
ip link set lo up

try veth            "veth pairs (every lab link)"                     required sh -c 'ip link add v0 type veth peer name v1'
try bridge          "VLAN-aware bridge (vlan_filtering)"              required sh -c 'ip link add br0 type bridge vlan_filtering 1 vlan_default_pvid 0'
try bridge-vlan     "per-port VLANs (access/trunk, pvid, untagged)"   required sh -c 'ip link set d0 master br0 && bridge vlan add dev d0 vid 10 pvid untagged && bridge vlan add dev br0 vid 10 self'
try bridge-stp      "kernel STP on a bridge"                          required sh -c 'ip link set br0 type bridge stp_state 1'
try svi             "802.1Q SVI on a bridge (vlan10)"                 required sh -c 'ip link add link br0 name vlan10 type vlan id 10'
try macvlan         "macvlan private mode (VRR virtual MAC)"          required sh -c 'ip link add link vlan10 name vlan10-v0 type macvlan mode private && ip link set vlan10-v0 address 00:00:5e:00:01:01'
try bond-lacp       "bond mode 802.3ad (LACP)"                        required sh -c 'ip link add bond0 type bond mode 802.3ad miimon 100 lacp_rate fast xmit_hash_policy layer3+4 && ip link set d1 down && ip link set d1 master bond0 && ip link set d2 down && ip link set d2 master bond0'
try bond-static     "bond mode balance-xor (static)"                  required sh -c 'ip link add bond1 type bond mode balance-xor'
try vrf             "VRF device + unreachable default route"          required sh -c 'ip link add vrf1 type vrf table 1001 && ip link set vrf1 up && ip link add d3 type dummy && ip link set d3 master vrf1 && ip route add vrf vrf1 unreachable default metric 4278198272'
try vxlan           "VXLAN device enslaved to a VLAN-aware bridge"    required sh -c 'ip link add vxlan10 type vxlan id 10 dstport 4789 local 10.255.255.1 nolearning && ip link set vxlan10 master br0 && bridge vlan add dev vxlan10 vid 10 pvid untagged'
try vxlan-l3vni     "L3VNI plumbing (vxlan -> bridge -> VRF)"         required sh -c 'ip link add br4001 type bridge && ip link add vxlan4001 type vxlan id 4001 dstport 4789 local 10.255.255.1 nolearning && ip link set vxlan4001 master br4001 && ip link set br4001 master vrf1'
try sysctl          "per-namespace sysctls (forwarding, rp_filter)"   required sh -c 'sysctl -w net.ipv4.ip_forward=1 net.ipv4.conf.all.rp_filter=0 >/dev/null'
try ipv6            "IPv6 enabled (BGP unnumbered needs link-local)"  required sh -c '[ "$(cat /proc/sys/net/ipv6/conf/all/disable_ipv6)" = 0 ]'
try vxlan-svd       "single VXLAN device (external + vnifilter)"      optional sh -c 'ip link add vxsvd type vxlan dstport 4789 local 10.255.255.1 external vnifilter && bridge vni add dev vxsvd vni 10'
try rdma-rxe        "Soft-RoCE (rdma_rxe) for the optional RDMA lab"  optional sh -c 'rdma link add rxe0 type rxe netdev v0'

# Functional test: do two Linux bonds really negotiate LACP over a veth pair?
lacp_functional() {
  ip netns add ka && ip netns add kb || return 1
  ip link add ka0 type veth peer name kb0 || return 1
  ip link add ka1 type veth peer name kb1 || return 1
  for n in a b; do
    i=0
    while [ $i -lt 2 ]; do
      ip link set k${n}${i} netns k${n}
      i=$((i + 1))
    done
    ip netns exec k${n} ip link add bondx type bond mode 802.3ad miimon 100 lacp_rate fast || return 1
    ip netns exec k${n} ip link set k${n}0 down
    ip netns exec k${n} ip link set k${n}1 down
    ip netns exec k${n} ip link set k${n}0 master bondx
    ip netns exec k${n} ip link set k${n}1 master bondx
    ip netns exec k${n} ip link set bondx up
    ip netns exec k${n} ip link set k${n}0 up
    ip netns exec k${n} ip link set k${n}1 up
  done
  tries=0
  while [ $tries -lt 12 ]; do
    if ip netns exec ka grep -q "Partner Mac Address: [0-9a-f:]*" /proc/net/bonding/bondx \
       && ! ip netns exec ka grep -q "Partner Mac Address: 00:00:00:00:00:00" /proc/net/bonding/bondx; then
      return 0
    fi
    tries=$((tries + 1)); sleep 1
  done
  return 1
}
try lacp-negotiation "two bonds negotiate LACP (partner MAC learned)" optional lacp_functional

echo "SUMMARY required_failures=$REQUIRED_FAIL"
[ "$REQUIRED_FAIL" -eq 0 ]
