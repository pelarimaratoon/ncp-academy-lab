"""Configuration tree: set/unset, diff, YAML in/out.

The tree mirrors NVUE's own structure (the YAML you see in ``nv config show``):

    interface:
      swp1:
        type: swp
        ip: {address: {10.0.0.1/24: {}}}

Every scalar is stored as a *string*; an empty dict ``{}`` marks a list member or a
presence-only entity.  Compact range keys (``swp1-2,5``) exist only in printed/loaded
YAML; internally every interface/VLAN has its own key.
"""
from __future__ import annotations

import copy
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import idlist, schema

Tree = Dict[str, Any]


class Config:
    def __init__(self, data: Optional[Tree] = None) -> None:
        self.data: Tree = data if data is not None else {}

    # ------------------------------------------------------------------ mutation
    def apply(self, op: str, assigns: Iterable[schema.Assignment]) -> None:
        touched = set()
        for path, value in assigns:
            if op == "set":
                self._set(path, value)
                if len(path) >= 2 and path[0] == "interface":
                    touched.add(path[1])
            else:
                self._unset(path)
        for name in touched:
            self._interface_defaults(name)

    def _set(self, path: Sequence[str], value: Optional[str]) -> None:
        cur = self.data
        for key in path[:-1]:
            nxt = cur.get(key)
            if not isinstance(nxt, dict):
                nxt = {}
                cur[key] = nxt
            cur = nxt
        last = path[-1]
        if value is None:
            if not isinstance(cur.get(last), dict):
                cur[last] = {}
        else:
            cur[last] = value

    def _unset(self, path: Sequence[str]) -> None:
        chain: List[Tuple[Tree, str]] = []
        cur: Any = self.data
        for key in path:
            if not isinstance(cur, dict) or key not in cur:
                return  # nothing to unset
            chain.append((cur, key))
            cur = cur[key]
        parent, key = chain[-1]
        del parent[key]
        kinds = schema.path_kinds(path)
        # prune keyword containers that became empty (never id entries such as an interface)
        for i in range(len(chain) - 2, -1, -1):
            holder, hkey = chain[i]
            if kinds[i] == "kw" and holder[hkey] == {}:
                del holder[hkey]
            else:
                break

    def _interface_defaults(self, name: str) -> None:
        entry = self.data.get("interface", {}).get(name)
        if not isinstance(entry, dict):
            return
        if "type" not in entry:
            inferred = schema.infer_interface_type(name)
            if inferred is None and "bond" in entry:
                inferred = "bond"
            if inferred:
                entry["type"] = inferred
        if entry.get("type") == "svi" and "vlan" not in entry:
            m = schema.VLAN_IF_RE.match(name)
            if m:
                entry["vlan"] = str(int(m.group(1)))

    # ------------------------------------------------------------------ access
    def get(self, *path: str, default: Any = None) -> Any:
        cur: Any = self.data
        for key in path:
            if not isinstance(cur, dict) or key not in cur:
                return default
            cur = cur[key]
        return cur

    def copy(self) -> "Config":
        return Config(copy.deepcopy(self.data))

    def is_empty(self) -> bool:
        return not self.data


# --------------------------------------------------------------------------- merge / patch
def expand_keys(tree: Any) -> Any:
    """Expand compact range keys (swp1-2,5) in loaded YAML into individual keys."""
    if not isinstance(tree, dict):
        return tree
    out: Tree = {}
    for key, val in tree.items():
        sub = expand_keys(val)
        keys = idlist.try_expand_key(str(key)) or [str(key)]
        for k in keys:
            out[k] = copy.deepcopy(sub)
    return out


def merge(dst: Tree, src: Tree) -> None:
    for key, val in src.items():
        if isinstance(val, dict) and isinstance(dst.get(key), dict):
            merge(dst[key], val)
        else:
            dst[key] = copy.deepcopy(val)


def remove_tree(dst: Tree, spec: Tree) -> None:
    """Apply an ``unset`` tree: ``{}`` means delete this key, otherwise recurse."""
    for key, val in spec.items():
        if key not in dst:
            continue
        if isinstance(val, dict) and val and isinstance(dst[key], dict):
            remove_tree(dst[key], val)
            if dst[key] == {} and key not in ("interface",):
                pass  # keep id entries; empty keyword containers are cosmetic
        else:
            del dst[key]


def apply_patch(data: Tree, items: Sequence[Any]) -> Tree:
    """Apply a list of ``{set: tree}`` / ``{unset: tree}`` items (nv config patch format)."""
    out = copy.deepcopy(data)
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("patch items must be mappings with 'set' or 'unset'")
        if "set" in item:
            merge(out, expand_keys(item["set"] or {}))
        if "unset" in item:
            remove_tree(out, expand_keys(item["unset"] or {}))
    cfg = Config(out)
    for name in list(out.get("interface", {})):
        cfg._interface_defaults(name)
    return cfg.data


# --------------------------------------------------------------------------- diff
def diff_trees(old: Tree, new: Tree) -> Tuple[Tree, Tree]:
    """Return (set_tree, unset_tree) turning ``old`` into ``new``."""
    set_t: Tree = {}
    unset_t: Tree = {}
    for key, nval in new.items():
        if key not in old:
            set_t[key] = copy.deepcopy(nval)
            continue
        oval = old[key]
        if isinstance(nval, dict) and isinstance(oval, dict):
            s, u = diff_trees(oval, nval)
            if s:
                set_t[key] = s
            if u:
                unset_t[key] = u
        elif nval != oval:
            set_t[key] = copy.deepcopy(nval)
    for key in old:
        if key not in new:
            unset_t[key] = {}
    return set_t, unset_t


# --------------------------------------------------------------------------- YAML
_BAD_START = set("-?:,[]{}#&*!|>'\"%@`")
_RESERVED = {"true", "false", "yes", "no", "null", "~"}


def _scalar(text: str, is_key: bool = False) -> str:
    if text == "":
        return "''"
    if text.lower() in _RESERVED or text[0] in _BAD_START or ": " in text or " #" in text:
        return "'%s'" % text.replace("'", "''")
    if is_key and ":" in text:
        return "'%s'" % text
    if text != text.strip():
        return "'%s'" % text
    return text


def compact_tree(tree: Any) -> Any:
    """Merge sibling keys with identical subtrees into range keys (swp1-2,5-6)."""
    if not isinstance(tree, dict):
        return tree
    comp = {k: compact_tree(v) for k, v in tree.items()}
    groups: Dict[str, List[str]] = {}
    order: List[str] = []
    for key in sorted(comp, key=idlist.natural_key):
        sig = repr(comp[key])
        if sig not in groups:
            groups[sig] = []
            order.append(sig)
        groups[sig].append(key)
    out: Tree = {}
    for sig in order:
        keys = groups[sig]
        rangeable = [k for k in keys if re.match(r"^[A-Za-z_]*\d+$", k)]
        rest = [k for k in keys if k not in rangeable]
        val = comp[keys[0]]
        if len(rangeable) > 1:
            out[idlist.compact(rangeable)] = val
        else:
            rest = keys
        for k in rest:
            out[k] = val
    return out


def dump_yaml(obj: Any, indent: int = 0) -> str:
    """Tiny YAML emitter for nested str/dict trees (NVUE style: ``key: {}`` for presence)."""
    lines: List[str] = []
    pad = " " * indent
    if isinstance(obj, dict):
        for key in sorted(obj, key=idlist.natural_key):
            val = obj[key]
            k = _scalar(str(key), True)
            if isinstance(val, dict):
                if val:
                    lines.append("%s%s:" % (pad, k))
                    lines.append(dump_yaml(val, indent + 2))
                else:
                    lines.append("%s%s: {}" % (pad, k))
            else:
                lines.append("%s%s: %s" % (pad, k, _scalar(str(val))))
    return "\n".join(l for l in lines if l != "")


def dump_patch(set_t: Tree, unset_t: Tree) -> str:
    """Render a diff the way `nv config diff` does: a list of set/unset documents."""
    parts: List[str] = []
    if set_t:
        parts.append("- set:\n" + dump_yaml(compact_tree(set_t), 4))
    if unset_t:
        parts.append("- unset:\n" + dump_yaml(compact_tree(unset_t), 4))
    return "\n".join(parts)


def load_yaml(text: str) -> Any:
    """Load YAML keeping every scalar as a string (so 'on' stays 'on', MACs stay MACs)."""
    try:
        import yaml  # type: ignore
    except ImportError as exc:  # pragma: no cover - PyYAML ships in the lab image
        raise RuntimeError("PyYAML is required to read YAML (it is installed in the lab image)") from exc

    class StrLoader(yaml.SafeLoader):
        pass

    StrLoader.yaml_implicit_resolvers = {}
    doc = yaml.load(text, Loader=StrLoader)  # noqa: S506 - SafeLoader subclass

    def norm(x: Any) -> Any:
        if isinstance(x, dict):
            return {str(k): norm(v) for k, v in x.items()}
        if isinstance(x, list):
            return [norm(v) for v in x]
        if x is None:
            return {}
        return str(x)

    return norm(doc)
