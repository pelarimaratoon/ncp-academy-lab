"""Interface / VLAN id lists such as ``swp1-3,5,8-9`` <-> ``['swp1', 'swp2', 'swp3', ...]``.

NVUE prints compact lists (``swp1-2,5-6,8-9``) where only the first element of a
run carries the prefix.  ``expand`` and ``compact`` are inverse operations.
"""
from __future__ import annotations

import re
from typing import Iterable, List, Optional

_NUM = re.compile(r"^\d+$")
_NUMRANGE = re.compile(r"^(\d+)-(\d+)$")
_PFXRANGE = re.compile(r"^([A-Za-z][A-Za-z_]*)(\d+)-(\d+)$")
_BREAKOUT = re.compile(r"^(swp\d+s)(\d+)-(\d+)$")
_PFXNUM = re.compile(r"^([A-Za-z][A-Za-z_]*)(\d+)$")
_SPLITNUM = re.compile(r"^([A-Za-z_]*)(\d+)$")
MAX_EXPAND = 4096


def natural_key(text: str) -> list:
    """Sort key that orders swp2 before swp10."""
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", text)]


def _check(lo: int, hi: int, tok: str) -> None:
    if hi < lo:
        raise ValueError("descending range %r" % tok)
    if hi - lo >= MAX_EXPAND:
        raise ValueError("range %r is too large" % tok)


def expand(spec: str) -> List[str]:
    """Expand ``swp1-2,5`` -> ['swp1', 'swp2', 'swp5'];  ``10-12`` -> ['10', '11', '12']."""
    out: List[str] = []
    prefix: Optional[str] = None
    for raw in spec.split(","):
        tok = raw.strip()
        if not tok:
            raise ValueError("empty element in %r" % spec)
        m = _NUMRANGE.match(tok)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            _check(lo, hi, tok)
            out.extend((prefix or "") + str(n) for n in range(lo, hi + 1))
            continue
        m = _BREAKOUT.match(tok)
        if m:
            lo, hi = int(m.group(2)), int(m.group(3))
            _check(lo, hi, tok)
            out.extend(m.group(1) + str(n) for n in range(lo, hi + 1))
            continue
        m = _PFXRANGE.match(tok)
        if m:
            prefix = m.group(1)
            lo, hi = int(m.group(2)), int(m.group(3))
            _check(lo, hi, tok)
            out.extend(prefix + str(n) for n in range(lo, hi + 1))
            continue
        if _NUM.match(tok):
            out.append((prefix or "") + tok)
            continue
        m = _PFXNUM.match(tok)
        if m:
            prefix = m.group(1)
        out.append(tok)
        if len(out) > MAX_EXPAND:
            raise ValueError("list %r is too large" % spec)
    return out


def compact(names: Iterable[str]) -> str:
    """Inverse of expand: ['swp1','swp2','swp5'] -> 'swp1-2,5'."""
    groups = {}
    others: List[str] = []
    for name in names:
        m = _SPLITNUM.match(name)
        if m:
            groups.setdefault(m.group(1), set()).add(int(m.group(2)))
        else:
            others.append(name)
    parts: List[str] = []
    for prefix in sorted(groups, key=lambda p: (p == "", p)):
        nums = sorted(groups[prefix])
        runs = []
        start = prev = nums[0]
        for n in nums[1:]:
            if n == prev + 1:
                prev = n
                continue
            runs.append((start, prev))
            start = prev = n
        runs.append((start, prev))
        for i, (lo, hi) in enumerate(runs):
            text = str(lo) if lo == hi else "%d-%d" % (lo, hi)
            parts.append((prefix if i == 0 else "") + text)
    parts.extend(sorted(others, key=natural_key))
    return ",".join(parts)


def try_expand_key(key: str) -> Optional[List[str]]:
    """If ``key`` is a compact list like 'swp1-2,5', return its elements, else None."""
    if not re.fullmatch(r"[A-Za-z0-9_,-]+", key):
        return None
    if "," not in key and not re.search(r"\d-\d", key):
        return None
    try:
        out = expand(key)
    except ValueError:
        return None
    if len(out) == 1 and out[0] == key:
        return None
    return out
