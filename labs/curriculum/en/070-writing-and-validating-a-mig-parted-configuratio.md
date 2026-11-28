# UC-070: Writing and validating a mig-parted configuration

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | MIG |
| Source material | Day 1 U4 (mig-parted config) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:18, 0.8 s) |

## Goal

Write a MIG Partition Editor config.yaml and check its skeleton automatically.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Create a config with the labels `all-disabled` and `all-1g.5gb`.
2. Validate: `mig-configs` -> label -> devices, mig-enabled, mig-devices.

## Solution

```bash
version: v1
mig-configs:
  all-disabled:
    - devices: all
      mig-enabled: false
  all-1g.5gb:
    - devices: all
      mig-enabled: true
      mig-devices:
        "1g.5gb": 7
```

## Automatic verification

```bash
make curriculum ID=70
```

Checks:

- the mig-parted YAML skeleton is valid

## Questions and answers

<details><summary>Which command applies it?</summary>

`sudo nvidia-mig-parted apply -f config.yaml -c all-1g.5gb`; MIG Manager makes it persistent across reboots.
</details>
