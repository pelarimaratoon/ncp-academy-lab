# UC-105: Computing PFC headroom

| | |
|---|---|
| Level | 6 - Specialist |
| Area | Congestion & lossless |
| Source material | Day 1 U2, Day 3 (PFC) |
| Type | CALC, computed and verified in Python |
| Estimated time | 20 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Compute the minimum headroom buffer per port per priority so PFC does not lose packets.

## Steps

1. Headroom = 2 x MTU (frames being sent on both sides) + in-flight data during the cable round trip + data during the pause reaction time.
2. Parameters: 400 Gbps, MTU 4096 B, 100 m cable (5 ns/m, one way), 1 us reaction time.
3. Round-trip in flight = 2 x 500 ns x 50 GB/s = 50,000 B; reaction = 1 us x 50 GB/s = 50,000 B.

## Solution

Verified expression: `2*4096 + 2*100*5e-9*(400e9/8) + 1e-6*(400e9/8)` = **108192**

```
headroom = 8,192 + 50,000 + 50,000 = 108,192 bytes per port per lossless priority. With 64 ports x 2 priorities that is over 13 MB just for headroom.
```

## Automatic verification

```bash
make curriculum ID=105
```

## Questions and answers

<details><summary>Why does a longer cable need more headroom?</summary>

More data is still in flight after the pause frame is sent; headroom must absorb it to avoid drops.
</details>

<details><summary>What happens with too little headroom?</summary>

Drops in a lossless network, which breaks the RoCE assumption and triggers large retransmissions.
</details>
