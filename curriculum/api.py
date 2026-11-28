"""Shared registry so that engine.py (run as a script) and the level modules see the same list."""
SPECS = []


def U(**kw):
    SPECS.append(kw)


def H(ip):
    """shell snippet that gives a bootcamp host an address on eth2"""
    return "ip addr flush dev eth2; ip addr add %s dev eth2; ip link set eth2 mtu 1500 up" % ip

# English overlays: EN[id] = {title, goal, steps, qa, checks, solution, drill}; see curriculum/en1.py ... en5.py
EN = {}


def E(uid, **fields):
    EN[uid] = fields
