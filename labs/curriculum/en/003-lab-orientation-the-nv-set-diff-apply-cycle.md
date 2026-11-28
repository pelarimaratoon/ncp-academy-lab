# UC-003: Lab orientation: the nv set, diff, apply cycle

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 3 U3 (NVUE) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:09, 1.2 s) |

## Goal

Run the basic NVUE cycle: change the pending configuration, view the diff, apply it, and see the result in Linux.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `make shell N=leaf1`.
2. Type `nv set system hostname leaf1` and `nv set interface swp1-2`.
3. `nv config diff`, then `nv config apply`.
4. `ip -br link` (swp1-2 UP) and `nv config history`.

## Solution

```bash
nv set system hostname leaf1
nv set interface swp1-2
nv config diff
nv config apply
```

## Automatic verification

```bash
make curriculum ID=3
```

Checks:

- swp1 comes up after apply
- swp5, which is not configured, stays down
- the revision history is recorded

## Questions and answers

<details><summary>What is the difference between nv set and nv config apply?</summary>

`nv set` only changes the pending configuration; `apply` activates it on the system.
</details>
