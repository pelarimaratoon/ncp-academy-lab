# NCP Academy course content

This folder holds all the course content shown in the UI (`make ui`). The UI itself is in `ui/static/`; only data lives here.

```
academy/
  course.json       6 modules (Day 1 to 5 and Deep dive): id, label, title, summary, source
  units/<id>.md     one unit per file: front matter + theory + a "## Quiz" section
  glossary.json     terms (id, term, def, unit, aka)
  commands.json     the command cheat sheet (cat, cmd, desc, unit, note)
  loader.py         the reader and validator (stdlib only, Python 3.9+)
```

Check everything after you change any content:

```bash
make content                          # or: python3 academy/loader.py
python3 academy/loader.py --study-map # the unit -> use case -> guide table (for docs/study-map.md)
make test                             # tests for the parser, quiz quality, content hygiene, and the UI server
```

## Unit format

The file name must equal the `id` (for example `d3-u3.md`). Front matter:

```yaml
---
id: d3-u3                       # permanent; used in user progress and links
module: d3                      # a module id from course.json
order: 3                        # the order inside the module
title: "NVUE: the configuration cycle, revisions, and history"
summary: One or two sentences for the unit card and for search.
source: Day 3 · Unit 3 (NVUE)   # a reference to the source unit number; do not copy its text
minutes: 45
level: 2                        # 1 to 5
objectives:                     # shown as "After this unit you can"
  - Explain ...
prereq: [d3-u1]                 # other unit ids (must exist)
practice: [3, 7, 8, 9]          # the use case (UC) numbers practiced in this unit
labs: [p01-first-steps]         # a labs/<name> folder that holds a guided practice
tags: [nvue, config]
---
```

A list can be written as `[a, b]` or as `- item` lines. Required: `id`, `module`, `order`, `title`, `summary`, `source`, `minutes`, `level`, `objectives`.

### The theory body

Ordinary Markdown (`##` and `###` headings become the table of contents; tables, nested lists, and code blocks with a copy button) plus:

| Syntax | Result |
|---|---|
| `> [!TIP] Title` (also `NOTE`, `WARNING`, `ANALOGY`, `EXAM`, `LAB`) | a colored callout box |
| `:::try Question` ... `:::` | a "try answering first" fold |
| a ` ```diagram ` block | a monospace text diagram |

The structure used by every unit: *Why it matters*, the concepts, commands and examples, an `> [!ANALOGY]` box for classic network engineers, an `> [!LAB]` box that is honest about what can run in the lab, *Common mistakes*, *Summary*, and then `## Quiz`.

### The quiz

The heading `## Quiz` is reserved; everything after it is questions:

```markdown
## Quiz

1. The question text (it may continue on the next line).
   - [ ] A plausible distractor :: why it is wrong
   - [x] The right answer :: why it is right
   - [ ] Another distractor :: why it is wrong
   > A general explanation (optional).
```

- The separator between an answer and its explanation is ` :: ` with a space on both sides (`std::vector` is safe).
- More than one `[x]` makes the question select-all-that-apply.
- Every question needs at least 3 options and at least 1 correct one, and **every option must have an explanation**. A unit needs at least 3 questions.
- A reader passes with 70%; a unit counts as mastered when the theory has been read **and** the quiz passed.

Rules that keep the quizzes honest (enforced by `tests/test_academy.py`):

1. **Keep the option lengths comparable.** Do not put all the detail in the right answer; put the detail in the explanation and make the distractors just as specific. The test checks the length ratio of the correct answer to the distractors and how often the correct answer is the longest option.
2. **Vary the position of the correct answer.** The UI shuffles the option order on every attempt, but the order in the file is also kept balanced.
3. Do not use "all of the above" or "A and B": the option order changes.
4. A distractor must be wrong for a reason that can be explained, not because of a wording trick.

## Glossary and commands

`glossary.json`: `{"id": "vtep", "term": "VTEP", "def": "...", "unit": "d4-u6", "aka": ["optional"]}`. The `id` is unique.

`commands.json`: `{"cat": "NVUE: basics", "cmd": "nv config diff", "desc": "...", "unit": "d3-u3", "note": "optional"}`. Categories are created automatically from the `cat` value. Only write commands that a unit actually discusses.

When `unit` is set, that id must exist. The global search (Cmd/Ctrl+K) indexes units, use cases, terms, and commands.

## What the validator checks

`make content` fails when there is: a duplicate unit id or a file name that differs from the `id`; a `module`, `prereq`, `practice`, or `labs` entry that does not exist; a quiz option without an explanation, fewer than 3 options, or no correct answer; a use case (of the 116) that is not mapped to any unit; or a broken glossary or command entry.

## Content rules

- **Write in your own words.** Sources are only referenced by unit number in `source`. Do not copy slide text.
- **Do not include lab credentials, training portal URLs, certificates, or quiz questions from the training material.** `tests/test_academy.py` rejects patterns for passwords, private keys, and URLs outside an allowed list.
- Some source slides are marked *NVIDIA CONFIDENTIAL* (Day 1 Unit 2). The unit `d1-u2` is conceptual only and was rewritten; **review it again before you publish the repository**.
- Knowledge from outside the slides goes in the **Deep dive** module and carries a `> [!NOTE] A deeper look, not new slides` box so it is not confused with NCP material.
- Be honest about the lab's limits: MLAG is not emulated, VRF needs a special kernel, PFC/DCQCN are models, and there are no GPUs, BCM, or Kubernetes.
- Numbers and commands must be defensible; label illustrative output as an "example".

## Adding a unit

1. Create `units/<id>.md` with complete front matter and a `## Quiz` (at least 3 questions).
2. Map the related use cases through `practice:` (every UC must be in at least one unit).
3. Add new terms and commands to `glossary.json` and `commands.json`.
4. Run `make content` and `make test`; open the unit in the UI and try its quiz.
5. Update `docs/study-map.md` with `python3 academy/loader.py --study-map`.

## License and credit

All the content was written from scratch for this project (MIT license, see `LICENSE`). Its learning flow (course path, lessons, quizzes, labs) was inspired by [AI Networking Academy](https://github.com/jurajliskalc/ai-networking-academy); no code or content was copied from it.
