# UC-074: Configuring tenant partitions in OpenSM

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Security |
| Source material | Day 2 U5 (partitions.conf) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:22, 18.4 s) |

## Goal

Write a partitions.conf for two tenants and load it into the SM (PKEY enforcement is not simulated).

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Edit `/etc/opensm/partitions.conf` in the simulator container.
2. Format: `<name>=<pkey>, ipoib : <portguid>=full, ...;`.
3. `pkill -HUP opensm`; make sure the SM stays MASTER.

## Solution

```bash
Default=0x7fff, ipoib : ALL=full;
tenant_a=0x0002, ipoib : 0x0000000000100002=full, 0x000000000010000a=full;
tenant_b=0x0003, ipoib : 0x0000000000100004=full, 0x000000000010000c=full;
```

## Automatic verification

```bash
make curriculum ID=74
```

Checks:

- two tenant partitions are written
- the SM stays master after the reload

## Questions and answers

<details><summary>What does ipoib mean in a partition definition?</summary>

A flag that makes the SM create the IPoIB multicast group for that partition.
</details>

<details><summary>Why can't it be tested in the simulator?</summary>

ibsim does not enforce PKEY on the data path and the SA refuses PKey table queries from untrusted requesters.
</details>
