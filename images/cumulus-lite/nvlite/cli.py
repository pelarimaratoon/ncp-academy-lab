"""Entry points: ``nv`` (NVUE-style CLI) and ``nvl`` (lab helper: load/reset/boot)."""
from __future__ import annotations

import json
import os
import shlex
import sys
from typing import Any, Dict, List, Optional, Sequence

from . import __version__, engine, schema, show, tree


def _err(msg: str) -> int:
    print("Error: %s" % msg, file=sys.stderr)
    return 1


def _stage(state: engine.State, op: str, tokens: Sequence[str]) -> None:
    cfg = tree.Config(state.get_pending())
    cfg = cfg.copy()
    cfg.apply(op, schema.parse(tokens, op))
    state.set_pending(cfg.data)


def _doc(data: Dict[str, Any]) -> str:
    return "- header:\n    model: nv-lite\n    nvue-api-version: nvue_v1\n    version: nv-lite %s\n" % __version__ + (
        "- set:\n" + tree.dump_yaml(tree.compact_tree(data), 4) if data else "")


def cmd_config(state: engine.State, args: List[str]) -> int:
    if not args:
        print("usage: nv config {apply,diff,save,show,history,patch,replace,detach}")
        return 1
    sub, rest = args[0], args[1:]
    if sub == "diff":
        names = [a for a in rest if not a.startswith("-")]
        old = state.resolve(names[0]) if names else state.applied
        new = state.resolve(names[1]) if len(names) > 1 else state.get_pending()
        s, u = tree.diff_trees(old, new)
        out = tree.dump_patch(s, u)
        if out:
            print(out)
        return 0
    if sub == "apply":
        names = [a for a in rest if not a.startswith("-")]
        if any(a.startswith("--confirm") for a in rest):
            return _err("'--confirm' (auto-rollback) is not supported by nv-lite")
        if names:
            state.set_pending(state.resolve(names[0]))
        runner = engine.Runner(dry="--dry-run" in rest, verbose="-v" in rest)
        try:
            rev = engine.apply_config(state.get_pending(), state, runner)
        except engine.ApplyError as exc:
            return _err(str(exc))
        print("applied [rev_id: %d]" % rev)
        return 0
    if sub == "save":
        state.save_startup()
        yaml_text = _doc(state.applied)
        try:
            os.makedirs(os.path.dirname(engine.STARTUP_YAML), exist_ok=True)
            with open(engine.STARTUP_YAML, "w") as fh:
                fh.write(yaml_text)
        except OSError:
            pass
        print("saved [rev_id: %d]" % state.rev())
        return 0
    if sub == "show":
        data = state.get_pending()
        if "json" in rest:
            print(json.dumps(data, indent=2, sort_keys=True))
        else:
            print(_doc(data))
        return 0
    if sub == "history":
        for h in state.history():
            print("- apply-id: n/%d\n  apply-meta:\n    method: %s\n    time: %s" % (h["id"], h["method"], h["time"]))
        return 0
    if sub == "detach":
        state.detach()
        return 0
    if sub in ("patch", "replace"):
        if not rest:
            return _err("usage: nv config %s <file.yaml>" % sub)
        try:
            with open(rest[0]) as fh:
                doc = tree.load_yaml(fh.read()) or []
        except (OSError, RuntimeError) as exc:
            return _err(str(exc))
        items = [d for d in doc if isinstance(d, dict) and ("set" in d or "unset" in d)]
        base = {} if sub == "replace" else state.get_pending()
        try:
            state.set_pending(tree.apply_patch(base, items))
        except ValueError as exc:
            return _err(str(exc))
        return 0
    return _err("unknown 'nv config' command %r" % sub)


def nv_main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print("nv-lite %s - NVUE-style CLI for the NCP lab (not real NVUE)\n"
              "  nv set <path> <value>      stage a change      nv unset <path>   remove a setting\n"
              "  nv config diff|apply|save|show|history|patch|replace|detach\n"
              "  nv show <path>             (maps to ip / bridge / vtysh)\n"
              "  append -h to any 'nv set ...' to list what may follow" % __version__)
        return 0
    if args[0] in ("-V", "--version"):
        print("nv-lite %s" % __version__)
        return 0
    cmd, rest = args[0], args[1:]
    state = engine.State()
    try:
        if cmd in ("set", "unset"):
            if rest and rest[-1] in ("-h", "--help", "?"):
                print("\n".join(schema.complete(rest[:-1])))
                return 0
            _stage(state, cmd, rest)
            return 0
        if cmd == "config":
            return cmd_config(state, rest)
        if cmd == "show":
            return show.run(rest)
    except schema.SchemaError as exc:
        return _err(str(exc))
    except engine.ApplyError as exc:
        return _err(str(exc))
    return _err("unknown command %r (try: nv -h)" % cmd)


# --------------------------------------------------------------------------- nvl helper
def parse_nv_file(path: str) -> List[List[str]]:
    cmds: List[List[str]] = []
    with open(path) as fh:
        for n, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("$"):
                line = line[1:].strip()
            toks = shlex.split(line)
            if toks[:1] != ["nv"] or len(toks) < 3 or toks[1] not in ("set", "unset"):
                if toks[:2] == ["nv", "config"]:
                    continue
                raise schema.SchemaError("%s:%d: only 'nv set/unset' lines are allowed: %s" % (path, n, line))
            cmds.append(toks[1:])
    return cmds


def nvl_main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    state = engine.State()
    if not args or args[0] in ("-h", "--help"):
        print("nvl load FILE.nv [--apply]   replace pending config with the nv set/unset lines in FILE\n"
              "nvl reset                    factory state: apply an empty config (all swp ports down)\n"
              "nvl boot                     container start: restore the saved startup config, else factory")
        return 0
    try:
        if args[0] == "load" and len(args) >= 2:
            cfg = tree.Config()
            for toks in parse_nv_file(args[1]):
                cfg.apply(toks[0], schema.parse(toks[1:], toks[0]))
            state.set_pending(cfg.data)
            if "--apply" in args:
                return cmd_config(state, ["apply"])
            return 0
        if args[0] == "reset":
            state.set_pending({})
            rc = cmd_config(state, ["apply"])
            state.save_startup()
            return rc
        if args[0] == "boot":
            startup = state.startup
            state.set_pending(startup or {})
            return cmd_config(state, ["apply"])
    except (schema.SchemaError, OSError) as exc:
        return _err(str(exc))
    return _err("unknown nvl command; try: nvl -h")


if __name__ == "__main__":  # pragma: no cover
    sys.exit(nv_main())
