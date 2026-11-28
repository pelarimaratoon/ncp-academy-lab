# UC-073: PKEY: full and limited membership bit

| | |
|---|---|
| Level | 4 - Advanced |
| Area | Security |
| Source material | Day 2 U5 (Partitions/PKEY) |
| Type | CALC, computed and verified in Python |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Extract the partition number and the membership from a 16-bit PKEY value.

## Steps

1. The most significant bit (MSB) of the PKEY: 1 = full member, 0 = limited member.
2. Partition number = the 15 low bits.
3. PKEY 0x8001: full member of partition 0x0001.

## Solution

Verified expression: `0x8001 & 0x7FFF` = **1**

```
Communication rules: full<->full yes; full<->limited yes; limited<->limited NO.
Example: 0xFFFF = default partition (0x7FFF) full; 0x7FFF = limited.
Use of limited: storage targets (initiators do not talk to each other), IPoIB management network.
```

## Automatic verification

```bash
make curriculum ID=73
```

## Questions and answers

<details><summary>Should the SM be full or limited?</summary>

Full; other members are limited so they can only talk to the SM/target, not to each other.
</details>

<details><summary>Who enforces PKEY?</summary>

The receiver at the link layer (HCA); the SM fills the port PKEY tables.
</details>
