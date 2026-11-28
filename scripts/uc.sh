#!/usr/bin/env bash
# uc.sh - AI-infrastructure use cases.   uc.sh <1|2|3|4> <action>
#   1 up|down|run     rail-optimized GPU fabric (own topology)      run = failover test
#   2 up|down         multi-tenant isolation (needs: make up)       up = apply, down = back to factory
#   3 run             ECMP / elephant-flow polarization (needs: make up && make solve P=05)
#   4 run|break|restore  InfiniBand fabric operations (needs: make ib-up)
set -euo pipefail
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
UC="${1:-}"; ACT="${2:-}"
U1=topologies/ui-ncp-uc1.clab.yml; P1=clab-ncp-uc1

load() { # load <container> <file.nv>
  printf '  %-8s ' "${1#*-uc*-}"; docker exec "$1" nvl load "/$2" --apply | tr '\n' ' '; echo
}

case "$UC:$ACT" in
  1:up)
    ./scripts/clab.sh deploy -t "$U1" --reconfigure 2>&1 | grep -vE 'hosts file|Failed fetching' | tail -2 || true
    for n in leaf1 leaf2 leaf3 leaf4 spine1 spine2; do load "$P1-$n" "labs/uc1-rail-fabric/solution/$n.nv"; done
    for s in 1 2 3 4; do
      cmd="sysctl -qw net.ipv4.conf.all.rp_filter=0 net.ipv4.conf.default.rp_filter=0"
      for r in 1 2 3 4; do
        cmd="$cmd; ip addr add 10.$r.$s.1/31 dev eth$r; ip link set eth$r mtu 9000 up; ip route add default via 10.$r.$s.0 dev eth$r table 10$r; ip rule add from 10.$r.$s.1 lookup 10$r"
      done
      docker exec "$P1-gpu$s" sh -c "$cmd"
    done
    echo "UC1 ready (BGP+BFD converge in ~15 s). Try: python3 validation/usecases.py uc1-failover  |  make verify P=uc1" ;;
  1:run) python3 validation/usecases.py uc1-failover ;;
  1:down)
    ./scripts/clab.sh destroy -t "$U1" --cleanup >/dev/null 2>&1 || true
    ./scripts/clab.sh destroy -t "$U1" --cleanup >/dev/null 2>&1 || true
    echo "UC1 destroyed." ;;
  2:up)
    for n in leaf1 leaf2 spine3 spine4; do load "clab-ncp-bootcamp-$n" "labs/uc2-tenancy/solution/$n.nv"; done
    while read -r host addr gw; do
      case "$host" in ''|\#*) continue;; esac
      docker exec "clab-ncp-bootcamp-$host" sh -c "ip addr flush dev eth2; ip route flush dev eth2; ip addr add $addr dev eth2; ip link set eth2 mtu 1500 up"
      echo "  $host eth2 $addr"
    done < labs/uc2-tenancy/hosts.conf
    echo "UC2 ready. make verify P=uc2" ;;
  2:down) ./scripts/lab.sh reset ;;
  3:run) python3 validation/usecases.py uc3-ecmp ;;
  4:run) python3 validation/usecases.py uc4-balance; docker exec ncp-ibsim ibhost "dgx01 mlx5_0" iblinkinfo | grep -c "Active" | sed 's/^/active links: /' ;;
  4:break) python3 validation/usecases.py uc4-break ;;
  4:restore) python3 validation/usecases.py uc4-restore ;;
  *) sed -n '2,7p' "$0"; exit 1 ;;
esac
