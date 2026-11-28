#!/usr/bin/env bash
# rdma.sh - Soft-RoCE lab.   up | test | shell <rdma1|rdma2> | down
# Needs a VM kernel with the rdma_rxe module (Colima/OrbStack after `modprobe rdma_rxe`; NOT Docker Desktop).
set -euo pipefail
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT"
TOPO=topologies/rdma.clab.yml; PFX=clab-ncp-rdma
case "${1:-}" in
  up)
    docker build -q -t ncp-lab/rdma-host:latest images/rdma-host >/dev/null
    ./scripts/clab.sh deploy -t "$TOPO" --reconfigure 2>&1 | grep -vE 'hosts file|Failed fetching' | tail -3 || true
    docker exec $PFX-leaf1 nvl load /labs/rdma/solution/leaf1.nv --apply
    n=1
    for h in rdma1 rdma2; do
      # The verbs char device is created in the VM after the container started, so mknod it inside (the node is privileged).
      docker exec "$PFX-$h" sh -c "ip addr flush dev eth1; ip addr add 172.16.50.$n/24 dev eth1; ip link set eth1 mtu 9000 up; rdma link add rxe_$h type rxe netdev eth1"
      docker exec "$PFX-$h" sh -c '
        mkdir -p /dev/infiniband
        for i in 1 2 3 4 5 6; do
          for d in /sys/class/infiniband_verbs/uverbs*; do
            [ "$(cat $d/ibdev 2>/dev/null)" = rxe_'$h' ] || continue
            [ -e /dev/infiniband/$(basename $d) ] || mknod /dev/infiniband/$(basename $d) c $(cut -d: -f1 $d/dev) $(cut -d: -f2 $d/dev)
            found=1
          done
          [ -n "${found:-}" ] && break; sleep 1
        done
        ls /dev/infiniband'
      n=$((n + 1))
    done
    docker exec "$PFX-rdma1" rdma link show
    echo "Ready: ./scripts/rdma.sh test" ;;
  test)
    docker exec "$PFX-rdma1" sh -c 'pkill ib_write_bw 2>/dev/null; true'
    docker exec -d "$PFX-rdma1" sh -c 'ib_write_bw -d rxe_rdma1 -x 1 -F -D 3 --report_gbits > /tmp/server.txt 2>&1'
    sleep 1
    echo "== ib_write_bw: rdma2 -> rdma1 (RDMA WRITE over RoCEv2, software emulated)"
    docker exec "$PFX-rdma2" ib_write_bw -d rxe_rdma2 -x 1 -F -D 3 --report_gbits 172.16.50.1 | sed -n '/#bytes/,$p'
    echo "== ib_write_lat"
    docker exec -d "$PFX-rdma1" sh -c 'ib_write_lat -d rxe_rdma1 -x 1 -F -n 200 > /tmp/lat.txt 2>&1'
    sleep 1
    docker exec "$PFX-rdma2" ib_write_lat -d rxe_rdma2 -x 1 -F -n 200 172.16.50.1 | sed -n '/#bytes/,$p' ;;
  shell) exec docker exec -it "$PFX-${2:?rdma1|rdma2|leaf1}" bash ;;
  down)
    ./scripts/clab.sh destroy -t "$TOPO" --cleanup >/dev/null 2>&1 || true
    ./scripts/clab.sh destroy -t "$TOPO" --cleanup >/dev/null 2>&1 || true
    echo "RDMA lab destroyed." ;;
  *) sed -n '2,3p' "$0"; exit 1 ;;
esac
