# UC-013: GUID, LID and GID: the three InfiniBand addresses

| | |
|---|---|
| Level | 1 - Beginner |
| Area | InfiniBand |
| Source material | Day 2 U2 (GUID, LID, GID) |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:20, 0.2 s) |

## Goal

Tell apart the L2 address (16-bit LID), the factory identity (64-bit GUID) and the L3 address (128-bit GID).

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. `ibstat`: note the Node GUID and the Base lid.
2. The default GID = subnet prefix (fe80::) + Port GUID.

## Automatic verification

```bash
make curriculum ID=13
```

Checks:

- 64-bit Node GUID
- 64-bit Port GUID

## Questions and answers

<details><summary>What is the default GID built from?</summary>

The 64-bit subnet prefix (default fe80::) combined with the 64-bit Port GUID; it looks like an IPv6 address.
</details>

<details><summary>Who changes the LID and who the GUID?</summary>

The LID is set by the SM and can change; the GUID is burned in by the vendor and persistent.
</details>
