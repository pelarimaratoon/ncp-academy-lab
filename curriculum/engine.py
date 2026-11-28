#!/usr/bin/env python3
"""Curriculum engine: runs the executable use cases and generates the study documents.

usage (from the repo root):
  python3 curriculum/engine.py list                 # table of all use cases
  python3 curriculum/engine.py run 54 [55 ...]      # run specific use cases
  python3 curriculum/engine.py run all|RUN|CALC     # run everything of a kind
  python3 curriculum/engine.py gen                  # regenerate labs/curriculum/*.md and the index

Kinds:  RUN    executed in the lab and verified automatically
        RUNVRF like RUN but needs a kernel with VRF (not Docker Desktop): skipped when unsupported
        CALC   computed in Python and compared with the expected value
        DRILL  command drill with answer key (no GPU/BCM/K8s here, NOT executed)
        TEORI  concept / design question with answer key (NOT executed)
"""
import importlib
import json
import math
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["PATH"] = os.path.expanduser("~/.docker/bin") + os.pathsep + os.environ.get("PATH", "")
SWITCHES = ["leaf1", "leaf2", "spine3", "spine4"]
HOSTS = ["host1", "host2", "host3", "host4"]
PFX = {"": "clab-ncp-bootcamp-", "uc1": "clab-ncp-uc1-"}
RESULTS_FILE = os.path.join(ROOT, "curriculum", "results.json")
LEVELS = {1: "Pemula", 2: "Dasar", 3: "Menengah", 4: "Lanjut", 5: "Pakar", 6: "Spesialis"}
from curriculum.api import EN, SPECS  # noqa: E402


def load_specs():
    SPECS.clear()
    for mod in ("level1", "level2", "level3", "level4", "level5", "level6", "en1", "en2", "en3", "en4", "en5", "en6"):
        try:
            importlib.import_module("curriculum." + mod) if ("curriculum." + mod) not in sys.modules else importlib.reload(sys.modules["curriculum." + mod])
        except ModuleNotFoundError as exc:
            if "curriculum.%s" % mod not in str(exc):
                raise
    SPECS.sort(key=lambda s: s["id"])
    return SPECS


# ------------------------------------------------------------------ docker helpers
def sh(args, timeout=120, input_text=None):
    p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, input=input_text)
    return p.returncode, (p.stdout + p.stderr)


def target(node):
    """node string -> docker exec prefix list"""
    if node.startswith("ib:") or node == "ib":
        hca = node[3:] or "dgx01 mlx5_0"
        return ["docker", "exec", "ncp-ibsim", "ibhost", hca, "sh", "-c"]
    if node == "local":
        return ["sh", "-c"]
    if node == "ibsim":
        return ["docker", "exec", "ncp-ibsim", "sh", "-c"]
    lab, _, name = node.rpartition(":")
    return ["docker", "exec", PFX[lab] + name, "sh", "-c"]


def dx(node, cmd, timeout=60):
    return sh(target(node) + [cmd], timeout)[1].strip()


def vrf_supported():
    rc, out = sh(["docker", "exec", PFX[""] + "leaf1", "sh", "-c", "ip link add nvprobe type vrf table 9 2>&1 && ip link del nvprobe && echo vrf-ok"])
    return out.strip().endswith("vrf-ok")


def read_nv(path):
    with open(path) as fh:
        return [l.strip() for l in fh if l.strip().startswith("nv ")]


def load_lines(node_container, lines):
    sh(["docker", "exec", "-i", node_container, "sh", "-c", "cat > /tmp/uc.nv"], 30, "\n".join(lines) + "\n")
    return sh(["docker", "exec", node_container, "nvl", "load", "/tmp/uc.nv", "--apply"], 120)


def apply_hosts_conf(path):
    with open(path) as fh:
        for line in fh:
            parts = line.split()
            if not parts or parts[0].startswith("#"):
                continue
            host, addr = parts[0], parts[1]
            gw = parts[2] if len(parts) > 2 else ""
            cmd = "ip addr flush dev eth2; ip route flush dev eth2; ip addr add %s dev eth2; ip link set eth2 mtu 1500 up" % addr
            if gw:
                cmd += "; ip route replace 172.16.0.0/16 via %s dev eth2" % gw
            sh(["docker", "exec", PFX[""] + host, "sh", "-c", cmd])


def prepare_bootcamp(spec):
    base = spec.get("base")
    setup = spec.get("setup", {})
    for n in SWITCHES:
        lines = []
        if base:
            lines += read_nv(os.path.join(ROOT, "labs", base, "solution", n + ".nv"))
        lines += setup.get(n, [])
        c = PFX[""] + n
        if lines:
            rc, out = load_lines(c, lines)
            if rc != 0:
                return "setup of %s failed: %s" % (n, out.strip()[-300:])
        else:
            sh(["docker", "exec", c, "nvl", "reset"], 120)
    for h in HOSTS:
        sh(["docker", "exec", PFX[""] + h, "sh", "-c", "ip addr flush dev eth2; ip route flush dev eth2; ip link set eth2 mtu 1500 up"])
    if base and spec.get("base_hosts", True) and os.path.exists(os.path.join(ROOT, "labs", base, "hosts.conf")):
        apply_hosts_conf(os.path.join(ROOT, "labs", base, "hosts.conf"))
    for h, cmd in spec.get("hosts", {}).items():
        sh(["docker", "exec", PFX[""] + h, "sh", "-c", cmd])
    return ""


def ib_fresh(routing=None):
    sh(["docker", "rm", "-f", "ncp-ibsim"])
    env = ["-e", "IB_ROUTING=%s" % routing] if routing else []
    sh(["docker", "run", "-d", "--name", "ncp-ibsim"] + env + ["ncp-lab/ibsim:latest"])
    time.sleep(12)


def lab_up(prefix):
    rc, out = sh(["docker", "ps", "--format", "{{.Names}}"])
    return prefix in out


# ------------------------------------------------------------------ run
def run_checks(spec, log):
    ok = True
    for chk in spec.get("checks", []):
        node, cmd, pattern, desc = chk
        neg = pattern.startswith("!")
        pat = pattern[1:] if neg else pattern
        deadline = time.time() + spec.get("timeout", 45)
        while True:
            out = dx(node, cmd, 90)
            hit = re.search(pat, out, re.S) is not None if pat else True
            good = (not hit) if neg else hit
            if good or time.time() > deadline:
                break
            time.sleep(3)
        log.append(("PASS" if good else "FAIL", desc or cmd, "" if good else out[-160:].replace("\n", " | ")))
        ok = ok and good
    return ok


def run_one(spec):
    log = []
    kind = spec["kind"]
    t0 = time.time()
    if kind in ("DRILL", "TEORI"):
        return {"status": "NOT_EXECUTED", "log": [], "secs": 0}
    if kind == "CALC":
        env = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        env.update({"sum": sum, "min": min, "max": max, "round": round, "abs": abs, "int": int, "float": float, "len": len, "range": range, "sorted": sorted})
        try:
            got = eval(spec["calc"], {"__builtins__": {}}, env)
        except Exception as exc:  # noqa: BLE001
            return {"status": "FAIL", "log": [("FAIL", "calc error", str(exc))], "secs": 0}
        exp, tol = spec["expect"], spec.get("tol", 0)
        good = (abs(got - exp) <= tol) if isinstance(exp, (int, float)) else got == exp
        log.append(("PASS" if good else "FAIL", "%s -> %r (expected %r)" % (spec["calc"], got, exp), ""))
        return {"status": "PASS" if good else "FAIL", "log": log, "secs": round(time.time() - t0, 1)}
    lab = spec.get("lab", "bootcamp")
    if kind == "RUNVRF" and not vrf_supported():
        return {"status": "SKIP_VRF", "log": [("SKIP", "kernel has no VRF (Docker Desktop)", "")], "secs": 0}
    if lab == "bootcamp":
        if not lab_up("clab-ncp-bootcamp-leaf1"):
            return {"status": "NO_LAB", "log": [("FAIL", "bootcamp lab is not running: make up", "")], "secs": 0}
        err = prepare_bootcamp(spec)
        if err:
            return {"status": "FAIL", "log": [("FAIL", "setup", err)], "secs": round(time.time() - t0, 1)}
    elif lab == "ib":
        if spec.get("fresh") or spec.get("ib_routing") or not lab_up("ncp-ibsim"):
            ib_fresh(spec.get("ib_routing"))
    elif lab == "uc1":
        if not lab_up("clab-ncp-uc1-leaf1"):
            return {"status": "NO_LAB", "log": [("FAIL", "uc1 lab is not running: make uc UC=1 A=up", "")], "secs": 0}
    for node, cmd in spec.get("pre", []):
        dx(node, cmd, 120)
    if spec.get("wait"):
        time.sleep(spec["wait"])
    ok = run_checks(spec, log)
    for node, cmd in spec.get("post", []):
        dx(node, cmd, 120)
    return {"status": "PASS" if ok else "FAIL", "log": log, "secs": round(time.time() - t0, 1)}


def apply_one(spec):
    """Put the lab into the state the use case starts from / ends in (the 'solution'), without running checks."""
    kind, lab = spec["kind"], spec.get("lab", "bootcamp")
    if kind not in ("RUN", "RUNVRF"):
        return "tidak ada lab untuk use case jenis %s" % kind
    if kind == "RUNVRF" and not vrf_supported():
        return "kernel tidak mendukung VRF (Docker Desktop)"
    if lab == "bootcamp":
        if not lab_up("clab-ncp-bootcamp-leaf1"):
            return "lab bootcamp belum berjalan: make up"
        err = prepare_bootcamp(spec)
        if err:
            return err
    elif lab == "ib":
        if spec.get("fresh") or spec.get("ib_routing") or not lab_up("ncp-ibsim"):
            ib_fresh(spec.get("ib_routing"))
    elif lab == "uc1" and not lab_up("clab-ncp-uc1-leaf1"):
        return "lab uc1 belum berjalan: make uc UC=1 A=up"
    for node, cmd in spec.get("pre", []):
        dx(node, cmd, 120)
    if spec.get("wait"):
        time.sleep(spec["wait"])
    return ""


def load_results():
    try:
        with open(RESULTS_FILE) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def save_result(uid, res):
    data = load_results()
    data[str(uid)] = {"status": res["status"], "secs": res["secs"], "when": time.strftime("%Y-%m-%d %H:%M")}
    with open(RESULTS_FILE, "w") as fh:
        json.dump(data, fh, indent=1, sort_keys=True)


def select(args):
    specs = load_specs()
    if not args or args == ["all"]:
        return [s for s in specs if s["kind"] in ("RUN", "RUNVRF", "CALC")]
    if args[0] in ("RUN", "RUNVRF", "CALC", "DRILL", "TEORI"):
        return [s for s in specs if s["kind"] == args[0]]
    ids = set(int(a) for a in args)
    return [s for s in specs if s["id"] in ids]


def order_for_run(specs):
    rank = {"bootcamp": 0, "ib": 1, "uc1": 2}
    return sorted(specs, key=lambda s: (rank.get(s.get("lab", "bootcamp"), 0) if s["kind"] in ("RUN", "RUNVRF") else -1, s["id"]))


# ------------------------------------------------------------------ docs / i18n
LEVELS_EN = {1: "Beginner", 2: "Basic", 3: "Intermediate", 4: "Advanced", 5: "Expert", 6: "Specialist"}
AREA_EN = {"Arsitektur NCP": "NCP Architecture", "Fondasi GPU": "GPU Fundamentals", "Control plane": "Control Plane", "Keamanan": "Security", "Performa": "Performance",
           "Desain": "Design", "Insiden": "Incidents", "Ujian": "Exam",
           "Kongesti & lossless": "Congestion & lossless", "Komputasi terdistribusi": "Distributed compute"}
SRC_EN = [("Seluruh", "All"), ("seluruh", "all"), ("pertanyaan lanjutan", "advanced question"), ("agregasi", "aggregation"), ("lab AI", "AI lab"), ("materi", "material"), ("Day 1 outline", "Day 1 outline")]
KIND_TEXT = {
    "id": {"RUN": "RUN, dijalankan di lab dan diverifikasi otomatis", "RUNVRF": "RUN-VRF, butuh kernel dengan VRF (OrbStack/Colima)", "CALC": "CALC, dihitung dan diverifikasi dengan Python",
           "DRILL": "DRILL, latihan perintah dengan kunci jawaban (tidak dieksekusi)", "TEORI": "TEORI, konsep/desain dengan kunci jawaban (tidak dieksekusi)"},
    "en": {"RUN": "RUN, executed in the lab and verified automatically", "RUNVRF": "RUN-VRF, needs a kernel with VRF (OrbStack/Colima)", "CALC": "CALC, computed and verified in Python",
           "DRILL": "DRILL, command drill with answer key (not executed)", "TEORI": "THEORY, concept/design with answer key (not executed)"}}
STATUS_TEXT = {
    "id": {"PASS": "LULUS (diverifikasi otomatis)", "FAIL": "GAGAL pada uji terakhir", "SKIP_VRF": "dilewati: butuh kernel dengan VRF (bukan Docker Desktop)",
           "NOT_EXECUTED": "tidak dieksekusi (tidak ada perangkat/kluster di laptop; kunci jawaban saja)", "NO_LAB": "lab belum berjalan", None: "belum diuji"},
    "en": {"PASS": "PASSED (verified automatically)", "FAIL": "FAILED in the last run", "SKIP_VRF": "skipped: needs a kernel with VRF (not Docker Desktop)",
           "NOT_EXECUTED": "not executed (no device/cluster on a laptop; answer key only)", "NO_LAB": "lab is not running", None: "not tested yet"}}
LAB_NEED = {
    "id": {"bootcamp": "`make up` (lab bootcamp berjalan)", "ib": "`make ib-up` (simulator InfiniBand berjalan)", "uc1": "`make uc UC=1 A=up` (fabric rail-optimized berjalan)", "model": "tidak perlu lab (model Python kecil)"},
    "en": {"bootcamp": "`make up` (bootcamp lab running)", "ib": "`make ib-up` (InfiniBand simulator running)", "uc1": "`make uc UC=1 A=up` (rail-optimized fabric running)", "model": "no lab needed (small Python model)"}}
LBL = {
    "id": dict(level="Level", area="Area", src="Sumber materi", kind="Jenis", mins="Estimasi", minutes="menit", status="Status uji", goal="Tujuan", prereq="Prasyarat", steps="Langkah",
               solution="Solusi", expr="Rumus/ekspresi yang diverifikasi", drill="Drill (kunci jawaban)", verify="Verifikasi otomatis", checks="Pemeriksaan", qa="Pertanyaan dan jawaban",
               pre2="Docker Desktop berjalan; perintah `make` dari folder proyek", base="Konfigurasi dasar: labs/%s/solution/<node>.nv (contoh leaf1). Terapkan: %s",
               title="Kurikulum 116 use case AI Infrastructure", howto="Cara memakai", types="Jenis use case (jujur tentang apa yang benar-benar dijalankan)", by_area="Per area"),
    "en": dict(level="Level", area="Area", src="Source material", kind="Type", mins="Estimated time", minutes="min", status="Test status", goal="Goal", prereq="Prerequisites", steps="Steps",
               solution="Solution", expr="Verified expression", drill="Drill (answer key)", verify="Automatic verification", checks="Checks", qa="Questions and answers",
               pre2="Docker Desktop running; run `make` from the project folder", base="Base configuration: labs/%s/solution/<node>.nv (example: leaf1). Apply with: %s",
               title="116 AI Infrastructure use cases", howto="How to use", types="Use case types (honest about what is really executed)", by_area="By area")}


def localize(s, lang):
    """Return the spec in the requested language ('id' = as authored)."""
    if lang != "en":
        return s
    o = dict(s)
    ov = EN.get(s["id"], {})
    for k in ("title", "goal", "steps", "solution", "src"):
        if k in ov:
            o[k] = ov[k]
    if "qa" in ov:
        o["qa"] = ov["qa"]
    if "drill" in ov and s.get("drill"):
        o["drill"] = [(c, e) for (c, _), e in zip(s["drill"], ov["drill"])]
    if "checks" in ov:
        o["checks"] = [(c[0], c[1], c[2], d) for c, d in zip(s.get("checks", []), ov["checks"])]
    o["area"] = AREA_EN.get(s["area"], s["area"])
    if "src" not in ov:
        t = s["src"]
        for a, b in SRC_EN:
            t = t.replace(a, b)
        o["src"] = t
    return o


def solution_text(s, lang="id"):
    out = []
    if s.get("solution"):
        out.append(s["solution"].rstrip())
    if s.get("base"):
        d = os.path.join(ROOT, "labs", s["base"])
        how = ("make uc UC=%s A=up" % s["base"][2]) if s["base"].startswith("uc") else ("make solve P=%s" % s["base"].split("-")[0][1:])
        head = "# " + LBL[lang]["base"] % (s["base"], how)
        try:
            body = "\n".join(read_nv(os.path.join(d, "solution", "leaf1.nv")))
        except OSError:
            body = ""
        out.append(head + ("\n" + body if body else ""))
    for node, lines in s.get("setup", {}).items():
        out.append("# --- %s ---\n%s" % (node, "\n".join(lines)))
    for host, cmd in s.get("hosts", {}).items():
        out.append("# --- %s (host) ---\n%s" % (host, cmd.replace("; ", "\n")))
    return "\n\n".join(out)


def level_name(lvl, lang):
    return (LEVELS_EN if lang == "en" else LEVELS)[lvl]


def doc_for(s0, results, lang="id"):
    s = localize(s0, lang)
    L_ = LBL[lang]
    r = results.get(str(s["id"]))
    status = STATUS_TEXT[lang].get(r["status"] if r else None)
    L = ["# UC-%03d: %s" % (s["id"], s["title"]), "", "| | |", "|---|---|",
         "| %s | %d - %s |" % (L_["level"], s["level"], level_name(s["level"], lang)), "| %s | %s |" % (L_["area"], s["area"]),
         "| %s | %s |" % (L_["src"], s["src"]), "| %s | %s |" % (L_["kind"], KIND_TEXT[lang][s["kind"]]),
         "| %s | %d %s |" % (L_["mins"], s.get("mins", 15), L_["minutes"]),
         "| %s | %s%s |" % (L_["status"], status, " (%s, %s s)" % (r["when"], r["secs"]) if r and r["status"] == "PASS" else ""), "",
         "## " + L_["goal"], "", s["goal"], ""]
    if s["kind"] in ("RUN", "RUNVRF"):
        L += ["## " + L_["prereq"], "", "- " + LAB_NEED[lang][s.get("lab", "bootcamp")], "- " + L_["pre2"], ""]
    L += ["## " + L_["steps"], ""] + ["%d. %s" % (i, t) for i, t in enumerate(s["steps"], 1)] + [""]
    sol = solution_text(s, lang)
    if s["kind"] == "CALC":
        L += ["## " + L_["solution"], "", "%s: `%s` = **%s**" % (L_["expr"], s["calc"], s["expect"]), ""]
        if sol:
            L += ["```", sol, "```", ""]
    elif sol:
        L += ["## " + L_["solution"], "", "```bash", sol, "```", ""]
    if s.get("drill"):
        L += ["## " + L_["drill"], ""]
        for cmd, expl in s["drill"]:
            L += ["```bash", cmd, "```", expl, ""]
    if s["kind"] in ("RUN", "RUNVRF", "CALC"):
        L += ["## " + L_["verify"], "", "```bash", "make curriculum ID=%d" % s["id"], "```", ""]
        if s.get("checks"):
            L += ["%s:" % L_["checks"], ""] + ["- %s" % c[3] for c in s["checks"]] + [""]
    if s.get("qa"):
        L += ["## " + L_["qa"], ""]
        for q, a in s["qa"]:
            L += ["<details><summary>%s</summary>\n\n%s\n</details>\n" % (q, a)]
    return "\n".join(L)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def gen():
    specs = load_specs()
    results = load_results()
    base_out = os.path.join(ROOT, "labs", "curriculum")
    os.makedirs(os.path.join(base_out, "en"), exist_ok=True)
    for lang, out in (("id", base_out), ("en", os.path.join(base_out, "en"))):
        for f in os.listdir(out):
            if f.endswith(".md"):
                os.remove(os.path.join(out, f))
        files = {}
        loc = [localize(s, lang) for s in specs]
        for s in loc:
            name = "%03d-%s.md" % (s["id"], slug(s["title"]))
            files[s["id"]] = name
            with open(os.path.join(out, name), "w") as fh:
                fh.write(doc_for(next(x for x in specs if x["id"] == s["id"]), results, lang))
        cnt = {}
        for s in specs:
            cnt[s["kind"]] = cnt.get(s["kind"], 0) + 1
        passed = sum(1 for s in specs if results.get(str(s["id"]), {}).get("status") == "PASS")
        L_ = LBL[lang]
        total = cnt.get("RUN", 0) + cnt.get("RUNVRF", 0) + cnt.get("CALC", 0)
        skipped = sum(1 for s in specs if results.get(str(s["id"]), {}).get("status") == "SKIP_VRF")
        if lang == "id":
            I = ["# " + L_["title"], "", "Belajar terstruktur dari pemula sampai pakar, mengikuti materi NCP HGX (Day 1-5) Anda. Urutan nomor = urutan belajar yang disarankan. English version: [en/README.md](en/README.md).", ""]
        else:
            I = ["# " + L_["title"], "", "Structured learning from beginner to expert, following your NCP HGX course material (Day 1-5). The numbering is the suggested study order. Bahasa Indonesia: [../README.md](../README.md).", ""]
        I += ["**%s:**" % L_["types"], ""]
        for k in ("RUN", "RUNVRF", "CALC", "DRILL", "TEORI"):
            if cnt.get(k):
                I.append("- **%s** (%d): %s" % (k if lang == "id" or k != "TEORI" else "THEORY", cnt[k], KIND_TEXT[lang][k].split(", ", 1)[1]))
        I += ["", ("Ringkasan uji terakhir: **%d** use case lulus verifikasi otomatis dari %d yang bisa diverifikasi (RUN/CALC); %d dilewati karena butuh VRF." if lang == "id" else "Last test summary: **%d** use cases passed automatic verification out of %d verifiable ones (RUN/CALC); %d skipped because they need VRF.") % (passed, total, skipped), "",
              "## " + L_["howto"], ""]
        if lang == "id":
            I += ["1. Buka use case sesuai urutan: baca Tujuan, kerjakan Langkah sendiri, lalu bandingkan dengan Solusi.",
                  "2. Untuk jenis RUN/CALC jalankan `make curriculum ID=NNN`: lab dikembalikan ke kondisi awal, solusi diterapkan, dan pemeriksaan otomatis dijalankan. Tanpa `ID` seluruh use case yang bisa diverifikasi dijalankan.",
                  "3. Prasyarat lab: `make up` (bootcamp), `make ib-up` (InfiniBand), `make uc UC=1 A=up` (rail fabric).", "4. Atau pakai UI: `make ui` lalu tombol Kurikulum.", ""]
        else:
            I += ["1. Open the use cases in order: read the Goal, work through the Steps yourself, then compare with the Solution.",
                  "2. For RUN/CALC types run `make curriculum ID=NNN`: the lab is reset, the solution is applied and the automatic checks run. Without `ID` every verifiable use case runs.",
                  "3. Lab prerequisites: `make up` (bootcamp), `make ib-up` (InfiniBand), `make uc UC=1 A=up` (rail fabric).", "4. Or use the UI: `make ui`, then the Curriculum button.", ""]
        hdr = ("| # | Use case | Area | Type | Source | Status |" if lang == "en" else "| # | Use case | Area | Jenis | Sumber | Status |")
        for lvl in range(1, 7):
            I += ["## Level %d - %s" % (lvl, level_name(lvl, lang)), "", hdr, "|---|---|---|---|---|---|"]
            for s in [x for x in loc if x["level"] == lvl]:
                r = results.get(str(s["id"]))
                names = ({"PASS": "passed", "FAIL": "failed", "SKIP_VRF": "needs VRF"} if lang == "en" else {"PASS": "lulus", "FAIL": "gagal", "SKIP_VRF": "butuh VRF"})
                st = names.get(r["status"] if r else "", "not tested" if lang == "en" else "belum diuji")
                if s["kind"] in ("DRILL", "TEORI"):
                    st = "-"
                I.append("| %03d | [%s](%s) | %s | %s | %s | %s |" % (s["id"], s["title"], files[s["id"]], s["area"], s["kind"], s["src"], st))
            I.append("")
        areas = {}
        for s in loc:
            areas.setdefault(s["area"], []).append(s["id"])
        I += ["## " + L_["by_area"], "", "| Area | Use case |", "|---|---|"] + ["| %s | %s |" % (a, ", ".join("%03d" % i for i in ids)) for a, ids in areas.items()] + [""]
        with open(os.path.join(out, "README.md"), "w") as fh:
            fh.write("\n".join(I))
    print("generated %d documents x 2 languages (id, en) + indexes in labs/curriculum/" % len(specs))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "gen":
        gen()
    elif cmd == "list":
        for s in load_specs():
            print("%03d  L%d  %-6s %-26s %s" % (s["id"], s["level"], s["kind"], s["area"][:26], s["title"]))
        print("total:", len(SPECS))
    elif cmd == "apply":
        for s in select(sys.argv[2:]):
            err = apply_one(s)
            print("UC-%03d %s: %s" % (s["id"], s["title"], err or "solusi diterapkan ke lab"))
    elif cmd == "run":
        specs = order_for_run(select(sys.argv[2:]))
        fails = 0
        if any(s.get("lab") == "uc1" and s["kind"] in ("RUN", "RUNVRF") for s in specs) and not lab_up("clab-ncp-uc1-leaf1"):
            print("starting uc1 lab ...")
            sh([os.path.join(ROOT, "scripts", "uc.sh"), "1", "up"], 900)
            time.sleep(25)
        for s in specs:
            res = run_one(s)
            save_result(s["id"], res)
            print("[%s] UC-%03d %s (%ss)" % (res["status"], s["id"], s["title"], res["secs"]))
            for st, d, extra in res["log"]:
                if st == "FAIL":
                    print("      FAIL %s :: %s" % (d, extra))
            fails += res["status"] == "FAIL"
        gen()
        return 1 if fails else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
