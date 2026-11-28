# Web UI: NCP Academy

```bash
make ui          # then open http://127.0.0.1:8088/ (the browser opens automatically)
```
The UI runs on your Mac (standard Python, nothing extra to install), listens only on `127.0.0.1`, and every API request needs a random token that is created when the server starts. Stop it with Ctrl-C.

`make ui` opens **NCP Academy**: the learning path (42 units, each with Theory, Practice, and Quiz), the Practice catalogue, the live lab, the practice exam, the reference, and your progress. The course content lives in `academy/` (run `make content` to validate it). The section "Legacy UI" below describes the previous interface, which is still available at http://127.0.0.1:8088/legacy.

## Pages

| Page | What you do there |
|---|---|
| **Home** | See your next step and your overall progress |
| **Learning path** | Browse the 6 modules and 42 units. Every unit has three tabs: **Theory** (the lesson), **Practice** (the related use cases and guided labs), and **Quiz** (the unit quiz, 70% to pass) |
| **Practice** | All 116 use cases, with filters for level and type. The practice player shows the goal, checkable steps, a copyable solution, and (for the runnable types) **Apply solution** and **Verify** buttons with a live console |
| **Live lab** | The live topology, a console for every node, the NVUE config editor, and Start / Stop / Reset to factory state for the lab |
| **Practice exam** | Random questions drawn from the quizzes of all units; the answers are revealed at the end and the score is split per module |
| **Reference** | The command cheat sheet, the glossary, and flashcards |
| **Progress** | What you have read, your quiz scores, and the units to review |
| **Settings** | Theme, plus export, import, and reset of your progress |

Press `Ctrl/Cmd + K` (or `/`) anywhere for a global search across units, practice items, glossary terms, and commands.

A unit counts as mastered only when its theory has been read **and** its quiz has been passed. Your progress is stored only in your browser (localStorage, per address and port); use Settings to export a backup.

## Legacy UI

The previous interface (one screen with the live topology and the list of 116 use cases) is still available at `/legacy`.

### The curriculum in the legacy UI (116 use cases)

The **Curriculum** button opens a left sidebar with the 116 use cases, grouped by level (different colors), with search (press `/`), a level filter (L1-L6), a type filter (Executed, Compute, Theory/Drill), and a status dot (green = passed automatic verification).

Click a use case and the right panel opens the **Use case** tab with:
- the goal, the lab prerequisites, and the source unit of the material;
- checkable **steps** with progress (saved in your browser);
- a copyable **solution** (the `nv` commands), the calculation expression for CALC types, or the answer key for DRILL types;
- the list of automatic checks and the questions and answers (collapsible);
- the buttons **Apply solution to lab** (sets the lab to the solution state), **Verify** (runs the automatic checks, then the status in the sidebar is refreshed), and **Mark done** (the progress count in the sidebar).

The topology in the middle stays live, so you can watch links come up, BGP sessions form, and host addresses appear as you apply a solution. DRILL/THEORY use cases have no apply or verify button because they are not executed on a laptop.

### What the legacy UI looks like
- The header shows live statistics: running nodes, Established BGP sessions, and links that are up.
- An animated green link = up on both ends, a dashed red link = an end is down, grey = the lab is not running. Every switch shows its port lamps and a BGP summary; hosts show their IP address.
- The ◐ button switches between the dark and light themes (remembered in the browser).

### What you can do
| Feature | How |
|---|---|
| See the live topology | A green node = a running container; a green link = the port is up on both ends, red = an end is down, grey = the lab is not running; the `BGP n/m` label = Established peers. Refreshed every 5 seconds |
| Move a node | Drag the node (the position is saved) |
| Edit the topology | **Edit topology**: `+ Switch`, `+ Host`, `+ Link` (click the source node and then the target; port names can be changed), `Delete selection`, **Save** |
| Run the topology | **Deploy** (saves, creates the containerlab file `topologies/ui-<name>.clab.yml`, then runs `containerlab deploy`), **Destroy** |
| A new lab | **New**: two leaves + two hosts as a start; give it a management subnet different from any other running lab |
| Node info | The Info tab: interfaces, state, addresses, BGP summary |
| Console | The Console tab: quick buttons (BGP, routes, EVPN, bridge, LLDP, `nv config diff`) or type any command |
| NVUE config | The nv Config tab: paste `nv set ...` lines, **Apply** (`nvl load` + `nv config apply`) and see the diff |
| Practices | For the `ncp-bootcamp` topology: pick a practice, **Solve**, **Verify**, **Reset** (the same as `make solve/verify/reset`) |

Topologies are saved as JSON in `ui/topologies/` (you can edit or commit them). The containerlab YAML files in `topologies/ui-*.clab.yml` are created automatically; delete them if you do not need them.

## Limits
- The console runs one command at a time (it is not an interactive terminal): full-screen programs (`vim`, `vtysh` without `-c`, `top`) do not fit; use `make shell N=leaf1` for those.
- Switches use the image `ncp-lab/switch` and hosts `ncp-lab/host`; there is no choice of other images, and no per-node MTU/ASN setting in the UI (set them through the Config tab or the console).
- Nodes get the port names `swpN` (switches) and `ethN` (hosts); a port may not be used twice.
- The config you apply is lost on `Destroy` unless you ran `nv config save` and the container was not removed.
- A topology change needs another **Deploy** (containerlab `--reconfigure` recreates the containers).
- Only tested on Docker Desktop (not on OrbStack/Colima).
