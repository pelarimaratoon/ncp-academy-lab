# UC-085: Drill: BCM monitoring, triggers and actions

| | |
|---|---|
| Level | 4 - Advanced |
| Area | BCM |
| Source material | Day 5 U3 (Monitoring) |
| Type | DRILL, command drill with answer key (not executed) |
| Estimated time | 25 min |
| Test status | not executed (no device/cluster on a laptop; answer key only) |

## Goal

Understand the chain data producer -> measurable -> trigger -> action (not executed: there is no BCM).

## Steps

1. Build an example: CPU temperature >= 100 C triggers a node power off.

## Drill (answer key)

```bash
# komponen
```
Data producer (sampling), measurable (metric, health check PASS/FAIL/UNKNOWN, enumeration), consolidator (day/hour/week average), trigger (true/false expression), action (script).

```bash
# severity
```
0 debug/info, 10 notice, 20 warning, 30 error, 40 alert; triggers are also monitored for flapping.

```bash
# action contoh
```
PowerOn, PowerOff, PowerReset, Drain, Undrain, Reboot, Shutdown, ImageUpdate, Event, killprocess, remount, testaction, e-mail to admins.

```bash
[bcm-head1]% monitoring setup use ldap
[bcm-head1->monitoring->setup[ldap]]% set disabled yes
[...]% commit
```
Disables the ldap health check through cmsh.

## Questions and answers

<details><summary>What is flapping?</summary>

A measurable that goes above and below the threshold repeatedly in a short time; BCM raises a flapping alert.
</details>
