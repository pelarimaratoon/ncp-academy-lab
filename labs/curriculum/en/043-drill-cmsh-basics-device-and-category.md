# UC-043: Drill: cmsh basics (device and category)

| | |
|---|---|
| Level | 2 - Basic |
| Area | BCM |
| Source material | Day 5 U2 dan hands-on P1 |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 20 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Practice the cmsh flow: view, add, clone a node, commit (not executed: there is no BCM).

## Steps

1. Write the command sequence, then compare with the key.

## Drill (answer key)

```bash
cmsh
[bcm]% device
[bcm->device]% list
```
Enter the management shell, device mode, list the nodes.

```bash
[bcm->device]% add physicalnode node002 10.141.0.2
[bcm->device*[node002*]% commit
```
Add a physical node; the change only takes effect after commit.

```bash
[bcm->device]% clone node001 node002
```
Duplicate a node's configuration.

```bash
[bcm]% category
[bcm->category]% list
```
Category mode: groups of nodes sharing configuration.

## Questions and answers

<details><summary>What does the * in the cmsh prompt mean?</summary>

There are changes that are not committed yet.
</details>
