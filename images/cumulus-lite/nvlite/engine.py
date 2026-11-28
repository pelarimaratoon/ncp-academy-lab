"""State (pending / applied / startup revisions) and the apply pipeline."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple

from . import render_frr, render_linux, validate

STATE_DIR = os.environ.get("NVLITE_DIR", "/var/lib/nvlite")
FRR_CONF = os.environ.get("NVLITE_FRR_CONF", "/etc/frr/frr.conf")
STARTUP_YAML = os.environ.get("NVLITE_STARTUP_YAML", "/etc/nvue.d/startup.yaml")


class ApplyError(Exception):
    pass


# --------------------------------------------------------------------------- command runner
class Runner:
    """Runs commands; ``dry`` only records them."""

    def __init__(self, dry: bool = False, verbose: bool = False) -> None:
        self.dry = dry
        self.verbose = verbose
        self.log: List[str] = []

    def run(self, argv: List[str], ignore: bool = False, input_text: Optional[str] = None) -> Tuple[int, str]:
        self.log.append(" ".join(argv))
        if self.verbose or self.dry:
            print("+ " + " ".join(argv))
        if self.dry:
            return 0, ""
        try:
            p = subprocess.run(argv, input=input_text, capture_output=True, text=True)
        except FileNotFoundError:
            if ignore:
                return 127, ""
            raise ApplyError("command not found: %s" % argv[0])
        out = (p.stdout or "") + (p.stderr or "")
        if p.returncode != 0 and not ignore:
            raise ApplyError("command failed: %s\n%s" % (" ".join(argv), out.strip()))
        return p.returncode, out


# --------------------------------------------------------------------------- state
class State:
    def __init__(self, base: Optional[str] = None) -> None:
        self.base = base or STATE_DIR
        os.makedirs(os.path.join(self.base, "revs"), exist_ok=True)

    def _path(self, name: str) -> str:
        return os.path.join(self.base, name)

    def _load(self, name: str, default: Any) -> Any:
        try:
            with open(self._path(name)) as fh:
                return json.load(fh)
        except (OSError, ValueError):
            return default

    def _save(self, name: str, data: Any) -> None:
        tmp = self._path(name + ".tmp")
        with open(tmp, "w") as fh:
            json.dump(data, fh, indent=1, sort_keys=True)
        os.replace(tmp, self._path(name))

    pending = property(lambda s: s._load("pending.json", None))
    applied = property(lambda s: s._load("applied.json", {}))
    startup = property(lambda s: s._load("startup.json", {}))

    def get_pending(self) -> Dict[str, Any]:
        p = self.pending
        return p if p is not None else self.applied

    def set_pending(self, data: Dict[str, Any]) -> None:
        self._save("pending.json", data)

    def detach(self) -> None:
        try:
            os.remove(self._path("pending.json"))
        except OSError:
            pass

    def rev(self) -> int:
        return int(self._load("meta.json", {}).get("rev", 0))

    def record_apply(self, data: Dict[str, Any], method: str) -> int:
        n = self.rev() + 1
        self._save("applied.json", data)
        self._save("revs/%d.json" % n, {"config": data, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "method": method})
        self._save("meta.json", {"rev": n})
        self.detach()
        return n

    def save_startup(self) -> None:
        self._save("startup.json", self.applied)

    def history(self) -> List[Dict[str, Any]]:
        out = []
        for n in range(self.rev(), 0, -1):
            rec = self._load("revs/%d.json" % n, None)
            if rec:
                out.append({"id": n, "time": rec.get("time", ""), "method": rec.get("method", "CLI")})
        return out

    def resolve(self, name: str) -> Dict[str, Any]:
        """empty | startup | applied | pending | <rev-id> | n/<rev-id>"""
        if name == "empty":
            return {}
        if name == "startup":
            return self.startup
        if name == "applied":
            return self.applied
        if name == "pending":
            return self.get_pending()
        m = re.fullmatch(r"(?:n/)?(\d+)", name)
        if m:
            rec = self._load("revs/%s.json" % m.group(1), None)
            if rec is None:
                raise ApplyError("revision %s does not exist" % name)
            return rec["config"]
        raise ApplyError("unknown revision %r (use empty, startup, applied, pending or a number)" % name)


# --------------------------------------------------------------------------- facts
def gather_facts(runner: Runner) -> Dict[str, Any]:
    facts: Dict[str, Any] = {"links": [], "swps": [], "sysmac": None, "vrf_supported": True}
    rc, out = runner.run(["ip", "-j", "-d", "link", "show"], ignore=True)
    try:
        links = json.loads(out) if rc == 0 and out.strip() else []
    except ValueError:
        links = []
    for l in links:
        name = l.get("ifname", "")
        kind = (l.get("linkinfo") or {}).get("info_kind")
        if kind:
            facts["links"].append({"ifname": name, "kind": kind})
        if re.fullmatch(r"swp\d+(s\d+)?", name):
            facts["swps"].append(name)
        if name == "eth0" and l.get("address"):
            mac = l["address"].split(":")
            facts["sysmac"] = "44:38:39:%s:%s:%s" % (mac[3], mac[4], mac[5])
    if not runner.dry:
        rc, _ = runner.run(["ip", "link", "add", "nvlite-probe", "type", "vrf", "table", "9999"], ignore=True)
        facts["vrf_supported"] = rc == 0
        if rc == 0:
            runner.run(["ip", "link", "del", "nvlite-probe"], ignore=True)
    return facts


# --------------------------------------------------------------------------- FRR
def _bgp_instances(frr_text: str) -> List[str]:
    return re.findall(r"^router bgp (\d+(?: vrf \S+)?)$", frr_text, flags=re.M)


def _vrf_blocks(frr_text: str) -> List[str]:
    return sorted(set(re.findall(r"^vrf (\S+)$", frr_text, flags=re.M)))


def apply_frr(runner: Runner, state: State, new_text: str) -> None:
    last_path = os.path.join(state.base, "frr.last")
    try:
        with open(last_path) as fh:
            old_text = fh.read()
    except OSError:
        old_text = ""
    if not runner.dry:
        os.makedirs(os.path.dirname(FRR_CONF), exist_ok=True)
        with open(FRR_CONF, "w") as fh:
            fh.write(new_text)
    cmds: List[str] = []
    for inst in reversed(_bgp_instances(old_text)):
        cmds += ["-c", "no router bgp %s" % inst]
    for vrf in _vrf_blocks(old_text):
        cmds += ["-c", "no vrf %s" % vrf]
    if cmds:
        runner.run(["vtysh", "-c", "configure terminal"] + cmds, ignore=True)
    runner.run(["vtysh", "-f", FRR_CONF], ignore=False)
    if not runner.dry:
        with open(last_path, "w") as fh:
            fh.write(new_text)


# --------------------------------------------------------------------------- apply
def apply_config(cfg: Dict[str, Any], state: State, runner: Runner, method: str = "CLI") -> int:
    facts = gather_facts(runner)
    errors, warnings = validate.validate(cfg, facts)
    for w in warnings:
        print("Warning: %s" % w)
    if errors:
        raise ApplyError("invalid configuration:\n  - " + "\n  - ".join(errors))
    hostname = cfg.get("system", {}).get("hostname") or os.uname().nodename
    plan = render_linux.build_plan(cfg, facts)
    for cmd in plan:
        runner.run(cmd.argv, ignore=cmd.ignore_errors)
    if cfg.get("system", {}).get("hostname"):
        runner.run(["hostname", hostname], ignore=True)
    apply_frr(runner, state, render_frr.build_frr(cfg, hostname))
    if runner.dry:
        return state.rev()
    return state.record_apply(cfg, method)
