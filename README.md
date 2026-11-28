# NCP HGX Fabric Lab

**Learn to run the network of an NVIDIA HGX GPU cluster, on your own laptop.**
A free, self-paced course (theory, hands-on labs, and quizzes) with a real lab that runs in Docker. No switches, no GPUs, no vendor account needed.

![NCP Academy home page](docs/screenshots/home.png)

## What is this?

- **A course.** 42 short lessons in 6 modules that follow the NCP (NVIDIA Certified Professional) HGX training days: GPUs, InfiniBand, Cumulus Linux, BGP/EVPN, Base Command Manager, Kubernetes, and AI networking.
- **A lab.** A small leaf-spine data center (2 spines, 2 leaves, 4 hosts) runs in Docker, plus an InfiniBand simulator. You type the same `nv set ...` commands as on a real Cumulus switch.
- **Practice that checks itself.** 116 exercises from beginner to expert. Most of them are verified automatically: click **Verify** and the lab tells you if you got it right.

Everything runs locally. It was built and tested on macOS with Apple Silicon; the images are multi-arch, so x86 machines with Docker work too.

## Quick start

### Option A: just study (theory and quizzes)

You only need **Python 3.9 or newer**.

```bash
git clone https://github.com/pelarimaratoon/ncp-academy-lab.git
cd ncp-academy-lab
make ui
```

Your browser opens **http://127.0.0.1:8088**. Start with **Learning path**. (No `make`? Run `python3 ui/server.py` instead.)

### Option B: study and do the hands-on labs

You also need **Docker Desktop** (give it 6 GB of memory or more) and `make`.

```bash
make build    # build the lab images, once (needs internet, a few minutes)
make up       # start the lab: 2 spines, 2 leaves, 4 hosts
make ui       # open the course in your browser
```

When you are done for the day: `make down`.
Not sure your computer can run everything? `make preflight` checks Docker, memory, and the kernel features.

## How to learn

Every lesson (a "unit") has three steps:

| Step | What you do | Time |
|---|---|---|
| **1. Theory** | Read the lesson: why it matters, how it works, the commands, and the common mistakes | 30 to 60 min |
| **2. Practice** | Do the exercises in the lab yourself. Stuck? Open the solution. Then click **Verify** | 10 to 30 min each |
| **3. Quiz** | Answer 4 to 6 scenario questions. Every answer is explained. Pass with 70% | 5 to 10 min |

A unit is complete when you have read it **and** passed its quiz. Your progress is saved in your browser, and the **Progress** page shows what to review. When you have finished the modules, try the **Practice exam**.

![A lesson in the Learning path](docs/screenshots/theory.png)

## What is inside

| Module | Topics | Units |
|---|---|---|
| **Day 1** | GPU foundations and the NCP HGX architecture (H100, cluster networks, storage, MIG, DCGM) | 5 |
| **Day 2** | InfiniBand: the Subnet Manager, LID/GUID, partitions (PKey), ibdiagnet, UFM | 6 |
| **Day 3** | Cumulus Linux and NVUE: interfaces, VLAN-aware bridge, bonds/LACP, STP, MLAG | 8 |
| **Day 4** | Layer 3 and overlays: VRR, VRF, FRR, BGP unnumbered, VXLAN, EVPN, symmetric routing | 10 |
| **Day 5** | Base Command Manager, Kubernetes with the GPU and Network Operators, performance testing | 7 |
| **Deep dive** | Beyond the slides: lossless RoCE (ECN/PFC/DCQCN), NCCL all-reduce, rail-optimized design, resilience, multi-tenancy, a capstone | 6 |

In total: **42 units** (about 28 hours), **211 quiz questions**, **116 exercises**, a glossary of **154 terms**, and a cheat sheet of **217 commands**. The full map of units, exercises, and labs is in [docs/study-map.md](docs/study-map.md).

## Screenshots

| Learning path | Quiz |
|---|---|
| ![Learning path](docs/screenshots/path.png) | ![Quiz](docs/screenshots/quiz.png) |
| **Practice** | **Live lab** |
| ![Practice](docs/screenshots/practice.png) | ![Live lab](docs/screenshots/lab.png) |

## Everyday commands

| I want to... | Run |
|---|---|
| Open the course | `make ui` |
| Start / stop the Ethernet lab | `make up` / `make down` |
| Start / stop the InfiniBand simulator | `make ib-up` / `make ib-down` |
| Wipe all switch configs (factory state) | `make reset` |
| Open a shell on a switch | `make shell N=leaf1` |
| Load the solution of guided practice 05 | `make solve P=05` |
| Check my work for practice 05 | `make verify P=05` |
| Check one exercise (1-116) | `make curriculum ID=54` |
| See every command | `make help` |

You can do everything from the web UI too. Your switch configuration only lives while the containers run; keep your own answers as `.nv` files (see `labs/*/solution/` for examples).

## What is real and what is simulated

This is a learning lab, not a hardware emulator. We try to be honest about it.

- **Real:** BGP, EVPN/VXLAN, STP, LACP bonds, VRR, Linux forwarding, and ECN marking. They run on FRR and the Linux kernel, the same stack that Cumulus Linux uses.
- **Not real Cumulus Linux:** a small translator (`nv-lite`) turns `nv set ...` into Linux and FRR commands. The `nv show` output looks different from real NVUE. See [docs/nv-lite.md](docs/nv-lite.md).
- **Simulated or modelled:** the InfiniBand fabric (subnet management only, no RDMA traffic), PFC and DCQCN (small Python models), and link speeds (not 400G).
- **Not emulated:** MLAG. VRF and symmetric routing need a kernel with VRF support, which Docker Desktop does not have (OrbStack or Colima work; see [docs/runtime.md](docs/runtime.md)).
- **No GPUs, Base Command Manager, or Kubernetes cluster:** those exercises are drills and calculations with an answer key.

Of the 116 exercises: 78 run in the lab and are verified automatically, 2 need a VRF-capable kernel, 12 are calculations checked in Python, and 24 are drills or theory with an answer key.

## Troubleshooting

| Problem | Try this |
|---|---|
| `make up` fails or is very slow | Make sure Docker Desktop is running and has 6 GB+ of memory, then run `make preflight` |
| Practice 07 (symmetric routing) is skipped | Docker Desktop has no VRF in its kernel. Use OrbStack or Colima ([docs/runtime.md](docs/runtime.md)) |
| **Verify** fails right after applying a config | BGP and EVPN need 10 to 30 seconds to converge. Wait and verify again |
| The UI cannot reach the lab | Check that the containers are running: `make status` |
| I want to start over | `make reset` wipes the switches; **Settings > Delete all progress** clears your course progress |

## Project layout

```
academy/      the course: 42 lessons (Markdown), glossary, commands      -> academy/README.md
curriculum/   the 116 exercises and their automatic checks
labs/         guided practices with solutions, and the exercise documents -> labs/README.md
ui/           the web UI (a small Python server with no dependencies + plain JavaScript)
images/       the switch/host image (FRR + nv-lite) and the InfiniBand simulator
validation/   automatic checks and small congestion/compute models
docs/         architecture, nv-lite, runtime notes, study map, UI guide
tests/        unit tests (make test, no Docker needed)
```

## Contributing

Pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Run `make test` and `make content` before you open one.

## License and credits

Released under the [MIT License](LICENSE).

This is an independent educational project. It is **not affiliated with or endorsed by NVIDIA**. NVIDIA, Cumulus Linux, NVUE, InfiniBand, and other names are trademarks of their owners. No NVIDIA training material is included: all lessons and guides are written in our own words and only refer to unit numbers.

Inspired by [raufarshad/ai-rocev2-lab](https://github.com/raufarshad/ai-rocev2-lab). The learning flow of the course (course path, lesson, quiz, lab) is inspired by [AI Networking Academy](https://github.com/jurajliskalc/ai-networking-academy); no code or content was copied.
