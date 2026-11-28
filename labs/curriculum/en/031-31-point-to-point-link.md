# UC-031: /31 point-to-point link

| | |
|---|---|
| Level | 2 - Basic |
| Area | Routing |
| Source material | Day 4 U9/U10 |
| Type | RUN, executed in the lab and verified automatically |
| Estimated time | 10 min |
| Test status | PASSED (verified automatically) (2026-11-27 18:13, 2.1 s) |

## Goal

Use /31 to save addresses on routed links.

## Prerequisites

- `make up` (bootcamp lab running)
- Docker Desktop running; run `make` from the project folder

## Steps

1. leaf1 swp1 10.9.9.0/31 and spine3 swp1 10.9.9.1/31.
2. Ping between both ends of the link.

## Solution

```bash
# --- leaf1 ---
nv set interface swp1 ip address 10.9.9.0/31

# --- spine3 ---
nv set interface swp1 ip address 10.9.9.1/31
```

## Automatic verification

```bash
make curriculum ID=31
```

Checks:

- ping over the /31 link

## Questions and answers

<details><summary>Why is /31 valid for a point-to-point link?</summary>

RFC 3021: no network/broadcast address is needed on a two-point link, so 2 addresses are enough.
</details>
