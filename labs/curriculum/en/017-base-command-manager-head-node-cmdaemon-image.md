# UC-017: Base Command Manager: head node, CMDaemon, image

| | |
|---|---|
| Level | 1 - Beginner |
| Area | BCM |
| Source material | Day 5 U1 (BCM Overview) |
| Type | THEORY, concept/design with answer key (not executed) |
| Estimated time | 15 min |
| Test status | not tested yet |

## Goal

Explain the role of BCM in provisioning and managing the cluster.

## Steps

1. Draw the head node, compute node, CMDaemon, database, cmsh, Base View.
2. Explain how a node is provisioned from a software image.

## Solution

```bash
Head node     : runs the main CMDaemon and the cluster database (node names, IPs, MACs); central LDAP.
Compute node  : runs a lightweight CMDaemon; talks SSL-encrypted with the head node.
Admin tools   : Base View (GUI) and cmsh (management shell).
Software image: a directory holding a full Linux filesystem = blueprint of a node; nodes are synchronized with the image on reboot.
Node category : a group of nodes sharing the same configuration.
```

## Questions and answers

<details><summary>What is the benefit of software image + category?</summary>

One change in the image/category propagates to many nodes and prevents server drift.
</details>
