#!/usr/bin/env bash
# lab.sh - day-to-day driver for the bootcamp (Ethernet) lab.
#   lab.sh up | down | status
#   lab.sh solve <NN>      apply the full solution of practice NN (e.g. 05, 04b) to all switches + hosts
#   lab.sh reset           factory state: empty config on every switch, hosts cleaned
#   lab.sh hosts <NN>      only (re)configure the hosts for practice NN
#   lab.sh shell <node>    bash in a node;  lab.sh vtysh <node>;  lab.sh exec <node> <cmd...>
set -euo pipefail
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOPO="${TOPO:-topologies/bootcamp.clab.yml}"
LAB="${LAB:-ncp-bootcamp}"
PFX="clab-$LAB"
SWITCHES="leaf1 leaf2 spine3 spine4"
HOSTS="host1 host2 host3 host4"
cd "$ROOT"

die() { echo "error: $*" >&2; exit 1; }
practice_dir() { local d; d=$(ls -d labs/p"$1"-* 2>/dev/null | head -1); [ -n "$d" ] || die "no practice '$1' (see labs/)"; echo "$d"; }

hosts_apply() { # hosts_apply <hosts.conf>
  while read -r host addr gw; do
    case "$host" in ''|\#*) continue;; esac
    docker exec "$PFX-$host" sh -c "ip addr flush dev eth2; ip route flush dev eth2; ip addr add $addr dev eth2; ip link set eth2 mtu 1500 up${gw:+; ip route replace 172.16.0.0/16 via $gw dev eth2}"
    echo "  $host: eth2 $addr${gw:+ (172.16.0.0/16 via $gw)}"
  done < "$1"
}

case "${1:-}" in
  up)
    ./scripts/clab.sh deploy -t "$TOPO" --reconfigure 2>&1 | grep -vE 'hosts file|Failed fetching latest' || true
    echo "Lab is up. Next:  make solve P=05   (or configure the switches yourself: make shell N=leaf1)" ;;
  down)
    # containerlab exits non-zero when it cannot edit /etc/hosts inside the helper container; harmless, so run twice.
    ./scripts/clab.sh destroy -t "$TOPO" --cleanup >/dev/null 2>&1 || true
    ./scripts/clab.sh destroy -t "$TOPO" --cleanup 2>&1 | grep -E 'no containerlab|Removing|ERROR' || true
    echo "Lab destroyed." ;;
  status)
    docker ps --filter "name=$PFX" --format 'table {{.Names}}\t{{.Status}}' ;;
  solve)
    d=$(practice_dir "${2:?usage: lab.sh solve <NN>}")
    echo "Applying $d to all switches ..."
    for n in $SWITCHES; do
      [ -f "$d/solution/$n.nv" ] || die "$d/solution/$n.nv missing"
      printf '  %-7s ' "$n"; docker exec "$PFX-$n" nvl load "/$d/solution/$n.nv" --apply | tr '\n' ' '; echo
    done
    [ -f "$d/hosts.conf" ] && { echo "Configuring hosts ..."; hosts_apply "$d/hosts.conf"; }
    echo "Done. BGP/EVPN/STP need ~10-30 s to converge; then: make verify P=${2}" ;;
  hosts)
    hosts_apply "$(practice_dir "${2:?usage: lab.sh hosts <NN>}")/hosts.conf" ;;
  reset)
    for n in $SWITCHES; do printf '  %-7s ' "$n"; docker exec "$PFX-$n" nvl reset | tr '\n' ' '; echo; done
    for h in $HOSTS; do docker exec "$PFX-$h" sh -c "ip addr flush dev eth2; ip route flush dev eth2" || true; done
    echo "Factory state: every swp port is admin-down, hosts have no address." ;;
  shell)  exec docker exec -it "$PFX-${2:?node}" bash ;;
  vtysh)  exec docker exec -it "$PFX-${2:?node}" vtysh ;;
  exec)   n="${2:?node}"; shift 2; exec docker exec -it "$PFX-$n" "$@" ;;
  *) sed -n '2,8p' "$0"; exit 1 ;;
esac
