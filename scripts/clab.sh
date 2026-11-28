#!/usr/bin/env bash
# clab.sh - run containerlab inside a container, so nothing but Docker is needed on macOS.
# usage: scripts/clab.sh deploy -t topologies/bootcamp.clab.yml
set -euo pipefail
export PATH="$HOME/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
CLAB_IMAGE="${CLAB_IMAGE:-ghcr.io/srl-labs/clab:0.83.0}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
exec docker run --rm -i --privileged --network host --pid host \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v /var/run/netns:/var/run/netns \
  -v /var/lib/docker/containers:/var/lib/docker/containers \
  -v /etc/hosts:/etc/hosts \
  -v "$ROOT":"$ROOT" -w "$ROOT" \
  "$CLAB_IMAGE" containerlab "$@"
