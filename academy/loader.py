#!/usr/bin/env python3
"""Loader and validator for the NCP Academy content (stdlib only, Python 3.9+).

Layout::

    academy/course.json            modules (day, title, summary ...)
    academy/units/<id>.md          one unit: front matter + theory + "## Quiz" section
    academy/glossary.json          terms
    academy/commands.json          command cheat sheet
    labs/<name>/README.md          guided practices (rendered in the UI as "Guided practices")

CLI:  python3 academy/loader.py                validate everything and print the statistics
      python3 academy/loader.py --study-map    print the unit -> use case / guided practice table (for docs/study-map.md)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADIR = os.path.join(ROOT, "academy")
UNITS_DIR = os.path.join(ADIR, "units")
LABS_DIR = os.path.join(ROOT, "labs")

INT_KEYS = {"order", "minutes", "level"}
LIST_KEYS = {"objectives", "prereq", "tags", "labs", "practice", "glossary"}
INTLIST_KEYS = {"practice"}
REQUIRED = ("id", "module", "order", "title", "summary", "source", "minutes", "level", "objectives")
ID_RE = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
KINDS_RUNNABLE = ("RUN", "RUNVRF")

_cache = {}


# ------------------------------------------------------------------ parsing
def _unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    return s


def parse_frontmatter(text, where="<text>"):
    """Return (meta, body). Supports ``key: value``, ``key: [a, b]`` and block lists (``- item``)."""
    text = text.lstrip("﻿")
    if not text.startswith("---\n"):
        raise ValueError("%s: file must start with a '---' front matter block" % where)
    end = text.find("\n---", 4)
    if end < 0:
        raise ValueError("%s: front matter is not closed with '---'" % where)
    head, body = text[4:end], text[end + 4:].lstrip("\n")
    meta, cur = {}, None
    for n, raw in enumerate(head.split("\n"), start=2):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m_item = re.match(r"^\s+-\s+(.*)$", raw) or re.match(r"^-\s+(.*)$", raw)
        if m_item and cur is not None and isinstance(meta.get(cur), list):
            meta[cur].append(_unquote(m_item.group(1)))
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", raw)
        if not m:
            raise ValueError("%s: front matter line %d is not 'key: value': %r" % (where, n, raw))
        key, val = m.group(1), m.group(2).strip()
        cur = key
        if val == "" and key in LIST_KEYS:
            meta[key] = []
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            meta[key] = [_unquote(x) for x in inner.split(",")] if inner else []
        else:
            meta[key] = _unquote(val)
    for k in INT_KEYS:
        if k in meta:
            try:
                meta[k] = int(meta[k])
            except (TypeError, ValueError):
                raise ValueError("%s: '%s' must be an integer, got %r" % (where, k, meta[k]))
    for k in INTLIST_KEYS:
        if k in meta:
            try:
                meta[k] = [int(x) for x in meta[k]]
            except (TypeError, ValueError):
                raise ValueError("%s: '%s' must be a list of integers" % (where, k))
    for k in LIST_KEYS:
        meta.setdefault(k, [])
    return meta, body


def split_quiz(body):
    """Split the body into (lesson_markdown, quiz_markdown) at the reserved '## Quiz' heading."""
    m = re.search(r"^##\s+Quiz\s*$", body, re.M)
    if not m:
        return body.rstrip() + "\n", ""
    return body[:m.start()].rstrip() + "\n", body[m.end():].strip("\n")


def parse_quiz(text):
    """Quiz syntax::

        1. Question text
           - [ ] wrong option :: why it is wrong
           - [x] right option :: why it is right
           > optional general explanation
    """
    qs, cur = [], None
    for raw in text.split("\n"):
        if not raw.strip():
            continue
        m = re.match(r"^(\d+)\.\s+(.*\S)\s*$", raw)
        if m:
            cur = {"q": m.group(2), "options": [], "explain": ""}
            qs.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^\s+[-*]\s+\[( |x|X)\]\s+(.*\S)\s*$", raw)
        if m:
            body = m.group(2)
            if " :: " in body:
                t, why = body.split(" :: ", 1)
            else:
                t, why = body, ""
            cur["options"].append({"t": t.strip(), "ok": m.group(1).lower() == "x", "why": why.strip()})
            continue
        m = re.match(r"^\s+>\s+(.*\S)\s*$", raw)
        if m:
            cur["explain"] = (cur["explain"] + " " + m.group(1)).strip()
            continue
        if re.match(r"^\s{2,}\S", raw) and not cur["options"]:
            cur["q"] += " " + raw.strip()
    for q in qs:
        q["multi"] = sum(1 for o in q["options"] if o["ok"]) > 1
    return qs


def headings(md):
    out, fence = [], False
    for line in md.split("\n"):
        if line.startswith("```"):
            fence = not fence
        if fence:
            continue
        m = re.match(r"^(#{2,3})\s+(.*\S)\s*$", line)
        if m:
            out.append({"level": len(m.group(1)), "text": m.group(2)})
    return out


def word_count(md):
    return len(re.findall(r"[A-Za-z0-9_\-/.]+", re.sub(r"```.*?```", " ", md, flags=re.S)))


# ------------------------------------------------------------------ loading
def _read(path):
    st = os.stat(path)
    key = (path, st.st_mtime_ns, st.st_size)
    hit = _cache.get(path)
    if hit and hit[0] == key:
        return hit[1]
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    _cache[path] = (key, text)
    return text


def _json(name):
    return json.loads(_read(os.path.join(ADIR, name)))


def load_unit_file(path):
    where = os.path.relpath(path, ROOT)
    meta, body = parse_frontmatter(_read(path), where)
    lesson, quiz_md = split_quiz(body)
    unit = dict(meta)
    unit["md"] = lesson
    unit["quiz"] = parse_quiz(quiz_md)
    unit["words"] = word_count(lesson)
    unit["file"] = where
    return unit


def all_units():
    units = []
    if os.path.isdir(UNITS_DIR):
        for f in sorted(os.listdir(UNITS_DIR)):
            if f.endswith(".md"):
                units.append(load_unit_file(os.path.join(UNITS_DIR, f)))
    return units


def course():
    """Modules with their units (metadata only, no lesson text)."""
    cfg = _json("course.json")
    units = all_units()
    mods = []
    for m in cfg["modules"]:
        us = sorted((u for u in units if u["module"] == m["id"]), key=lambda u: u["order"])
        mm = dict(m)
        mm["units"] = [_unit_card(u) for u in us]
        mods.append(mm)
    return {"title": cfg.get("title", "NCP Academy"), "modules": mods}


def _unit_card(u):
    card = {k: u.get(k) for k in ("id", "order", "title", "summary", "source", "minutes", "level", "prereq", "practice", "labs", "tags")}
    card["nq"] = len(u["quiz"])
    card["words"] = u["words"]
    return card


def unit(uid):
    if not ID_RE.match(uid or ""):
        raise ValueError("bad unit id")
    path = os.path.join(UNITS_DIR, uid + ".md")
    if not os.path.isfile(path):
        raise ValueError("no such unit")
    u = load_unit_file(path)
    u["headings"] = headings(u["md"])
    return u


def quiz_bank():
    bank = []
    for u in all_units():
        for i, q in enumerate(u["quiz"]):
            bank.append({"unit": u["id"], "module": u["module"], "n": i, "q": q["q"], "options": q["options"], "multi": q["multi"], "explain": q["explain"]})
    return bank


def glossary():
    return _json("glossary.json")


def commands():
    return _json("commands.json")


def guide_code(name):
    m = re.match(r"^p(\d{2}b?)-", name)
    if m:
        return m.group(1)
    if name == "ib-sim":
        return "ib"
    m = re.match(r"^uc([1-4])-", name)
    return "uc" + m.group(1) if m else ""


def guides():
    out = []
    if os.path.isdir(LABS_DIR):
        for name in sorted(os.listdir(LABS_DIR)):
            if os.path.isfile(os.path.join(LABS_DIR, name, "README.md")) and re.match(r"^[a-z0-9][a-z0-9-]{0,40}$", name) and name not in ("curriculum", "rdma"):
                title = name
                for line in _read(os.path.join(LABS_DIR, name, "README.md")).split("\n"):
                    if line.startswith("# "):
                        title = line[2:].strip()
                        break
                out.append({"name": name, "title": title, "code": guide_code(name)})
    return out


def guide(name):
    if not re.match(r"^[a-z0-9][a-z0-9-]{0,40}$", name or ""):
        raise ValueError("bad guide name")
    d = os.path.join(LABS_DIR, name)
    rd = os.path.join(d, "README.md")
    if not os.path.isfile(rd):
        raise ValueError("no such guide")
    md = _read(rd)
    md = re.sub(r"<details><summary>(.*?)</summary>", lambda m: ":::try " + m.group(1), md)
    md = md.replace("</details>", ":::")
    files = {}
    sol = os.path.join(d, "solution")
    if os.path.isdir(sol):
        for f in sorted(os.listdir(sol)):
            p = os.path.join(sol, f)
            if os.path.isfile(p) and os.path.getsize(p) < 60000:
                files[f] = _read(p)
    hosts = _read(os.path.join(d, "hosts.conf")) if os.path.isfile(os.path.join(d, "hosts.conf")) else ""
    title = next((l[2:].strip() for l in md.split("\n") if l.startswith("# ")), name)
    return {"name": name, "title": title, "code": guide_code(name), "md": md, "solution": files, "hosts": hosts}


def search_index():
    items = []
    for u in all_units():
        text = " ".join([u["summary"], " ".join(u.get("objectives", [])), " ".join(h["text"] for h in headings(u["md"])), re.sub(r"[`*_>#|]", " ", u["md"])[:6000]])
        items.append({"k": "unit", "id": u["id"], "title": u["title"], "sub": u["source"], "text": text, "url": "#/unit/" + u["id"]})
    try:
        for g in glossary():
            items.append({"k": "term", "id": g["id"], "title": g["term"], "sub": "Glossary", "text": g["def"] + " " + " ".join(g.get("aka", [])), "url": "#/ref/glossary?q=" + g["id"]})
        for c in commands():
            items.append({"k": "cmd", "id": c["cmd"], "title": c["cmd"], "sub": c.get("cat", "Commands"), "text": c["desc"], "url": "#/ref/commands?q=" + c["cmd"].split(" ")[0]})
    except (OSError, ValueError, KeyError):
        pass
    return items


# ------------------------------------------------------------------ validation
def _ucs():
    sys.path.insert(0, ROOT)
    from curriculum import engine  # noqa: WPS433
    engine.load_specs()
    return {s["id"]: s for s in engine.SPECS}


def validate():
    """Return (errors, warnings, stats)."""
    errors, warnings = [], []
    try:
        cfg = _json("course.json")
    except (OSError, ValueError) as exc:
        return ["course.json: %s" % exc], [], {}
    mod_ids = [m["id"] for m in cfg.get("modules", [])]
    if len(set(mod_ids)) != len(mod_ids):
        errors.append("course.json: duplicate module id")
    for m in cfg.get("modules", []):
        for k in ("id", "title", "summary", "level"):
            if k not in m:
                errors.append("course.json: module %r lacks '%s'" % (m.get("id"), k))
    units = []
    for f in sorted(os.listdir(UNITS_DIR)) if os.path.isdir(UNITS_DIR) else []:
        if not f.endswith(".md"):
            continue
        try:
            units.append(load_unit_file(os.path.join(UNITS_DIR, f)))
        except ValueError as exc:
            errors.append(str(exc))
    ids = [u["id"] for u in units]
    uset = set(ids)
    try:
        ucs = _ucs()
    except Exception as exc:  # pragma: no cover
        ucs = {}
        errors.append("cannot load the use cases: %s" % exc)
    covered = set()
    seen_order = {}
    nq = 0
    for u in units:
        w = u["file"]
        for k in REQUIRED:
            if k not in u or u[k] in ("", [], None):
                errors.append("%s: missing '%s'" % (w, k))
        if not ID_RE.match(u.get("id", "")):
            errors.append("%s: bad id %r" % (w, u.get("id")))
        elif os.path.basename(w) != u["id"] + ".md":
            errors.append("%s: file name must be <id>.md" % w)
        if ids.count(u.get("id")) > 1:
            errors.append("%s: duplicate unit id" % w)
        if u.get("module") not in mod_ids:
            errors.append("%s: unknown module %r" % (w, u.get("module")))
        key = (u.get("module"), u.get("order"))
        if key in seen_order:
            errors.append("%s: same module/order as %s" % (w, seen_order[key]))
        seen_order[key] = w
        for p in u.get("prereq", []):
            if p not in uset:
                errors.append("%s: prereq %r is not a unit" % (w, p))
        for p in u.get("practice", []):
            if ucs and p not in ucs:
                errors.append("%s: practice %r is not a use case id" % (w, p))
            covered.add(p)
        for lab in u.get("labs", []):
            if not os.path.isfile(os.path.join(LABS_DIR, lab, "README.md")):
                errors.append("%s: labs/%s/README.md does not exist" % (w, lab))
        if not (1 <= u.get("level", 0) <= 6):
            errors.append("%s: level must be 1..6" % w)
        if len(u.get("objectives", [])) < 2:
            warnings.append("%s: fewer than 2 objectives" % w)
        if u["words"] < 150:
            warnings.append("%s: lesson is very short (%d words)" % (w, u["words"]))
        for sec in ("Why it matters", "Summary"):
            if not re.search(r"^##\s+%s\s*$" % sec, u["md"], re.M):
                warnings.append("%s: no '## %s' section" % (w, sec))
        qz = u["quiz"]
        if not qz:
            errors.append("%s: the unit has no quiz (## Quiz)" % w)
        elif len(qz) < 3:
            warnings.append("%s: only %d quiz questions (aim for 4+)" % (w, len(qz)))
        for i, q in enumerate(qz, start=1):
            nq += 1
            tag = "%s quiz Q%d" % (w, i)
            if len(q["options"]) < 3:
                errors.append("%s: needs at least 3 options" % tag)
            if not any(o["ok"] for o in q["options"]):
                errors.append("%s: no correct option ([x])" % tag)
            if all(o["ok"] for o in q["options"]):
                errors.append("%s: every option is marked correct" % tag)
            for o in q["options"]:
                if not o["why"]:
                    errors.append("%s: option %r has no ':: explanation'" % (tag, o["t"][:40]))
    for uid, s in sorted(ucs.items()):
        if uid not in covered:
            errors.append("use case %03d (%s) is not listed in any unit's 'practice'" % (uid, s["title"][:50]))
    # glossary / commands
    terms = 0
    try:
        seen = set()
        for g in glossary():
            terms += 1
            for k in ("id", "term", "def"):
                if not g.get(k):
                    errors.append("glossary: entry %r lacks '%s'" % (g.get("id") or g.get("term"), k))
            if g.get("id") in seen:
                errors.append("glossary: duplicate id %r" % g.get("id"))
            seen.add(g.get("id"))
            if g.get("unit") and g["unit"] not in uset:
                errors.append("glossary: %r refers to unknown unit %r" % (g.get("id"), g["unit"]))
    except (OSError, ValueError) as exc:
        warnings.append("glossary.json: %s" % exc)
    cmds = 0
    try:
        for c in commands():
            cmds += 1
            for k in ("cat", "cmd", "desc"):
                if not c.get(k):
                    errors.append("commands: entry %r lacks '%s'" % (c.get("cmd"), k))
            if c.get("unit") and c["unit"] not in uset:
                errors.append("commands: %r refers to unknown unit %r" % (c.get("cmd"), c["unit"]))
    except (OSError, ValueError) as exc:
        warnings.append("commands.json: %s" % exc)
    stats = {"modules": len(mod_ids), "units": len(units), "questions": nq, "words": sum(u["words"] for u in units),
             "use_cases": len(ucs), "covered": len(covered & set(ucs)), "terms": terms, "commands": cmds}
    return errors, warnings, stats


def study_map_md():
    """Markdown tables (one per module): unit -> source slides, use cases and guided practices."""
    out = []
    for m in course()["modules"]:
        out.append("### %s: %s" % (m["label"], m["title"]))
        out.append("")
        out.append("| Unit | Title | Source | Use cases | Guided practice | Min |")
        out.append("|---|---|---|---|---|---|")
        for u in m["units"]:
            ucs = ", ".join("%03d" % n for n in (u.get("practice") or [])) or "-"
            labs = ", ".join("`%s`" % x for x in (u.get("labs") or [])) or "-"
            out.append("| `%s` | %s | %s | %s | %s | %d |" % (u["id"], u["title"], u["source"], ucs, labs, u["minutes"]))
        out.append("")
    return "\n".join(out)


def main():
    if "--study-map" in sys.argv[1:]:
        print(study_map_md())
        return 0
    errors, warnings, st = validate()
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        print("\nContent has %d error(s)." % len(errors))
        return 1
    print("Content OK: %(modules)d modules, %(units)d units, %(questions)d quiz questions, %(words)d lesson words, "
          "%(covered)d/%(use_cases)d use cases mapped, %(terms)d glossary terms, %(commands)d commands" % st)
    return 0


if __name__ == "__main__":
    sys.exit(main())
