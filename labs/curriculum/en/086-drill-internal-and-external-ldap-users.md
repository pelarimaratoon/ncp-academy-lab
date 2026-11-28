# UC-086: Drill: internal and external LDAP users

| | |
|---|---|
| Level | 4 - Advanced |
| Area | BCM |
| Source material | Day 5 U4 (User management) |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Manage users in BCM and understand external LDAP integration (not executed).

## Steps

1. Write the commands to create and delete a user in cmsh.
2. List the requirements for external LDAP integration.

## Drill (answer key)

```bash
[root@bcm10 ~]# cmsh
[bcm10]% user
[bcm10->user]% add testuser
[bcm10->user*[testuser*]]% commit
```
Create a user; a password is required before the user can log in.

```bash
[bcm10->user]% remove -d testuser; commit
```
Delete a user (option -d).

```bash
# LDAP eksternal
```
Port 636 on the head node ShoreWall must be open; the head node and external nodes must resolve each other; the ldap health check is modified (permanent user) or disabled; LDAP clients point straight to the external server for small clusters, replication (provider -> consumer) for large ones; ports 389/689 open.

## Questions and answers

<details><summary>Why replicate LDAP for large clusters?</summary>

It reduces traffic to the external server and keeps logins working when the external server is hard to reach.
</details>
