# UC-008: nv config patch and replace with YAML

| | |
|---|---|
| Level | 1 - Beginner |
| Area | Cumulus / NVUE |
| Source material | Day 4 lab guide Practice 1 (patch/replace) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:10, 1.0 s) |

## Goal

Change the configuration from a YAML file, the usual route for automation.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Create `patch.yaml`: `- set: {interface: {swp3-4: {type: swp}}}`.
2. `nv config patch patch.yaml`, then `nv config diff`.
3. Note the range key `swp3-4`.

## Solution

```bash
echo '- set: {interface: {swp3-4: {type: swp}}}' > patch.yaml
nv config patch patch.yaml
nv config diff
```

## Automatic verification

```bash
make curriculum ID=8
```

Checks:

- the YAML patch produces a swp3-4 range diff

## Questions and answers

<details><summary>Why is YAML a good fit for automation?</summary>

The configuration becomes data that templates can generate, Git can store and pipelines can apply idempotently.
</details>
