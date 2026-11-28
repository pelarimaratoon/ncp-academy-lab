# Practice 01: First steps with `nv`

**Material:** Day 3 Units 2-4, lab guide Practice 1. **Goal:** use `nv set / unset / config diff / apply / save / history / patch`, and understand that an unconfigured port is admin-down.

## Setup
```bash
make up && make reset
make shell N=leaf1          # prompt: cumulus@leaf1:mgmt:~#
```

## Tasks
1. See the factory state: `ip -br link` (every `swp` is DOWN) and `nv config show`.
2. Set the name and bring up the ports in use:
   ```
   nv set system hostname leaf1
   nv set interface swp1,swp2,swp5,swp6,swp8,swp9
   nv config diff          # the pending change, not active yet
   nv config apply         # -> applied [rev_id: N]
   ```
   Expected `diff` answer: `interface: swp1-2,5-6,8-9: type: swp`.
3. Check: `ip -br link`, `lldpctl | head -20` (LLDP neighbors), `nv config history`.
4. Remove the inter-leaf links: `nv unset interface swp5-6`, then `nv config diff` and `nv config apply`.
5. Save: `nv config save`. Try `nv config diff applied` and `nv config diff empty applied`.
6. YAML patch: create `patch.yaml` containing `- set: {interface: {swp1-2: {type: swp}}}`, then run `nv config patch patch.yaml` and `nv config diff`.
7. Repeat for leaf2, spine3, and spine4 (the spines use swp1-4).

Check the result: `make solve P=01` applies the answer; `make verify P=01` checks that all ports are up.

<details><summary>Questions</summary>

- *Why does `nv set` not change the network right away?* Because it only changes the pending configuration; `nv config apply` is what changes the system.
- *What is the difference between `nv config save` and `apply`?* `apply` activates the configuration now; `save` makes it the startup configuration (restored on boot).
</details>
