# NCP HGX Fabric Lab

**English** | [Bahasa Indonesia](README.id.md)

Learn AI-cluster networking on your laptop: a **Cumulus-style Ethernet fabric** (BGP, EVPN/VXLAN, ECN), an **InfiniBand subnet simulator**, and **116 hands-on use cases** with steps, solutions and automatic verification. No switches, no GPUs, no vendor account. Runs natively on Apple Silicon and x86.

![levels](https://img.shields.io/badge/use%20cases-116-blue) ![license](https://img.shields.io/badge/license-MIT-green)

## Quick start (5 minutes)

You need **Docker** (Docker Desktop, 6 GiB+ RAM for the VM), `make` and Python 3.9+.

```bash
git clone https://github.com/pelarimaratoon/ncp-hgx-fabric-lab.git && cd ncp-hgx-fabric-lab
make build          # build the images (once, needs internet)
make up             # start 2 leaf + 2 spine + 4 host
make ui             # open http://127.0.0.1:8088
```

In the web UI, click **Curriculum**, pick a use case, press **Apply solution** then **Verify**.

Or use the terminal:

```bash
make solve P=05     # load the BGP practice solution
make verify P=05    # automatic checks
make shell N=leaf1  # a switch shell: try  nv config diff , vtysh , bridge vlan show
make curriculum ID=103   # verify any use case (ID 1-116)
make down           # stop everything
```

Stuck? `make preflight` tells you what your Docker can and cannot run.

## What you get

| | |
|---|---|
| **Fabric** | 2 leaf + 2 spine + 4 hosts on FRR + Linux, configured with an `nv set ...` CLI (**nv-lite**) |
| **InfiniBand** | ibsim + OpenSM + `infiniband-diags` (`make ib-up`) |
| **Use cases** | 116 in 6 levels, easy to hard, in **English and Indonesian**: [English index](labs/curriculum/en/README.md) |
| **Web UI** | live topology, topology editor, console, config box, curriculum with steps and solutions (EN/ID toggle) |
| **Congestion** | real ECN marking (`tc red ecn`), PFC and DCQCN as small models |
| **Compute** | a real 4-node ring all-reduce over the fabric |

Use case levels: 1 Beginner, 2 Basic, 3 Intermediate, 4 Advanced, 5 Expert, 6 Specialist (ECN/PFC/DCQCN, all-reduce).

## Commands

| Do this | Run |
|---|---|
| Start / stop the fabric | `make up` / `make down` |
| Start / stop InfiniBand | `make ib-up` / `make ib-down` |
| Reset switches to factory state | `make reset` |
| Web UI | `make ui` |
| Unit tests (no Docker) | `make test` |
| All commands | `make help` |

Your switch config lives only while the containers run. Save your own answers as `.nv` files (see `labs/*/solution/`). Details: [docs/ui.md](docs/ui.md), [docs/nv-lite.md](docs/nv-lite.md).

## Honest limits

This is a learning lab, not a hardware simulator.

- **Not real Cumulus Linux.** `nv-lite` translates `nv set ...` into FRR and Linux commands; output formats differ from real NVUE.
- **Real:** BGP, EVPN, STP, LACP, VRR, Linux forwarding, ECN marking.
- **Modelled:** PFC and DCQCN (veth has no DCB), the InfiniBand data path (subnet management only), GPU/BCM/Kubernetes topics (answer-key use cases).
- **Needs a different kernel:** VRF / symmetric routing (Practice 07 and UC-082, UC-083, marked *RUN-VRF*) is unavailable on Docker Desktop; Soft-RoCE did not work in any runtime tested.
- Link speeds and forwarding performance are not realistic (veth, not 400G).

Of the 116 use cases, 78 are verified automatically in the lab, 2 need VRF, 12 are calculations checked in Python, and 24 are theory/drill with answer keys. Full list and limits: [labs/curriculum/en/README.md](labs/curriculum/en/README.md), [docs/runtime.md](docs/runtime.md).

## Repository layout

```
Makefile        daily commands (make help)
curriculum/     the 116 use cases (level1-6.py = Indonesian, en1-6.py = English) and the runner
labs/           practice guides, solutions, generated curriculum docs
images/         switch/host image (FRR + nv-lite), InfiniBand simulator
ui/             the web UI (python stdlib server + one HTML file)
validation/     automatic checks and congestion/compute helpers
docs/           architecture, nv-lite, runtime notes, study map
tests/          nv-lite unit tests
```

## Contributing and license

Pull requests welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).

This is an independent educational project. It is **not affiliated with or endorsed by NVIDIA**; NVIDIA, Cumulus Linux, NVUE, InfiniBand and other names are trademarks of their owners. No NVIDIA training material is included; guides are written in our own words. Inspired by [`raufarshad/ai-rocev2-lab`](https://github.com/raufarshad/ai-rocev2-lab).
