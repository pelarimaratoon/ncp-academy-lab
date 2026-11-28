# UC-067: InfiniBand: comparing topology snapshots

| | |
|---|---|
| Level | 3 - Intermediate |
| Area | InfiniBand |
| Source material | Day 2 U4 (UFM topology compare) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 25 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:22, 20.4 s) |

## Goal

Mimic topology compare: snapshot before and after a link failure, then diff.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ibnetdiscover > a.topo`.
2. Cut a link (ibsim Unlink), re-sweep the SM.
3. `ibnetdiscover > b.topo`, then `diff a.topo b.topo`.

## Automatic verification

```bash
make curriculum ID=67
```

Checks:

- the topology diff shows the change

## Questions and answers

<details><summary>Which UFM feature is equivalent?</summary>

Topology Compare: a master topology is stored as the reference and compared daily or on demand.
</details>
