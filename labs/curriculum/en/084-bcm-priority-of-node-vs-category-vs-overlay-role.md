# UC-084: BCM: priority of node vs category vs overlay roles

| | |
|---|---|
| Level | 4 - Advanced |
| Area | BCM |
| Source material | Day 5 U2 (Roles, overlay) |
| Type | CALC, computed and verified in Python |
| Estimated time | 15 min |
| Test status | PASSED (verified automatically) (2026-11-28 07:14, 0.0 s) |

## Goal

Decide which role applies when there are roles from the category (250), an overlay (500 default) and the node (750).

## Steps

1. A role at category level has a fixed priority of 250; at node level a fixed 750.
2. An overlay uses 0-1000 except 250 and 750; the default is 500.
3. The highest priority wins.

## Solution

Verified expression: `max(250, 500, 750)` = **750**

```
A role assigned directly to the node (750) beats the default overlay (500) and the category role (250).
```

## Automatic verification

```bash
make curriculum ID=84
```

## Questions and answers

<details><summary>Can an overlay have priority 750?</summary>

No: 250 and 750 are forbidden for overlays so they are not ambiguous with category and node roles.
</details>
