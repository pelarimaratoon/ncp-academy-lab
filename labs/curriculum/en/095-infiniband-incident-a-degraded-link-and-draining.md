# UC-095: InfiniBand incident: a degraded link and draining it

| | |
|---|---|
| Level | 5 - Expert |
| Area | Incidents |
| Source material | Day 2 U3, U4 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 35 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:23, 21.6 s) |

## Goal

Find the link with high errors and take it out of the fabric without breaking service.

## Prerequisites

- `make ib-up` (InfiniBand simulator running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. Inject errors on leaf01 uplink port 21.
2. Detect: `perfquery 2 21` shows a high SymbolErrorCounter.
3. Mitigate: remove the link (Unlink), re-sweep the SM.
4. Verify: every destination goes through port 22 and the path still exists.

## Automatic verification

```bash
make curriculum ID=95
```

Checks:

- the high-error port 21 is detected
- no destination goes through port 21 any more
- traffic still flows through spine02

## Questions and answers

<details><summary>Why is draining better than leaving the erroring link?</summary>

A high-BER link causes retransmissions and collective stalls; removing it beats jittery throughput.
</details>
