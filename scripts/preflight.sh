#!/usr/bin/env bash
# preflight.sh - can this machine run the labs?  Checks Docker, CPU, memory and the container VM's kernel.
set -uo pipefail
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHECK_IMAGE="${CHECK_IMAGE:-ncp-lab/switch:latest}"
ok() { printf '  \033[32mOK\033[0m   %s\n' "$*"; }
bad() { printf '  \033[31mFAIL\033[0m %s\n' "$*"; FAILED=1; }
warn() { printf '  \033[33mWARN\033[0m %s\n' "$*"; }
FAILED=0

echo "Host"
command -v docker >/dev/null 2>&1 && ok "docker CLI: $(command -v docker)" || { bad "docker CLI not found (install Docker Desktop, Colima or OrbStack)"; exit 1; }
docker info >/dev/null 2>&1 && ok "docker daemon reachable (context: $(docker context show 2>/dev/null))" || { bad "docker daemon is not running - start Docker Desktop"; exit 1; }
ok "CPU architecture: $(uname -m)   (images are built natively; no x86 emulation needed)"
mem=$(docker info --format '{{.MemTotal}}' 2>/dev/null || echo 0)
[ "${mem:-0}" -ge 5500000000 ] && ok "memory for containers: $((mem / 1073741824)) GiB" || warn "container VM has $((mem / 1073741824)) GiB RAM; give it >= 6 GiB for comfort"

echo "Container VM kernel (runs a throw-away container)"
docker image inspect "$CHECK_IMAGE" >/dev/null 2>&1 || { bad "image $CHECK_IMAGE not built yet - run: make build"; exit 1; }
out=$(docker run --rm -i --privileged --entrypoint sh "$CHECK_IMAGE" -s < "$ROOT/scripts/kernel-check.sh" 2>&1) || true
echo "$out" | while read -r lvl id rest; do
  case "$lvl" in
    INFO) echo "  kernel: $id $rest" ;;
    PASS) ok "$id - ${rest%% --*}" ;;
    FAIL) bad "$id - $rest" ;;
    WARN) warn "$id - $rest" ;;
  esac
done
echo "$out" | grep -q '^FAIL vrf ' && VRF=no || VRF=yes
echo
echo "What you can run here:"
echo "  - Practices 01-06 (L2/L3, bonds, STP, VRR, BGP unnumbered, VXLAN-EVPN L2) ..... yes"
[ "$VRF" = yes ] && echo "  - Practice 07 + VRF tenancy (symmetric routing, L3 VNI) ............................ yes" \
                 || echo "  - Practice 07 + VRF tenancy (symmetric routing, L3 VNI) ............................ NO  (kernel has no VRF; see docs/runtime.md)"
echo "  - InfiniBand simulator (ibsim + OpenSM) .............................................. yes (no kernel features needed)"
echo "$out" | grep -q '^WARN rdma-rxe' && echo "  - Soft-RoCE / RDMA perf tests ....................................................... NO  (no rdma_rxe module)"
exit $FAILED
