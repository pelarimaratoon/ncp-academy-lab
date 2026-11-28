"""Tests for the NCP Academy: course content, the Markdown/quiz parser and the UI server.

No Docker needed.  Run with:  make test   (or: python3 -m unittest discover -s tests -v)
"""
import collections
import http.client
import importlib.util
import json
import os
import re
import statistics
import sys
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from academy import loader  # noqa: E402


class ParserTests(unittest.TestCase):
    def test_frontmatter(self):
        text = ("---\nid: a-u1\nmodule: a\norder: 2\nminutes: 20\nlevel: 1\nprereq: [x-u1, x-u2]\n"
                "practice: [1, 02, 30]\nobjectives:\n  - one\n  - \"two: with a colon\"\n---\nBody\n")
        meta, body = loader.parse_frontmatter(text)
        self.assertEqual(meta["order"], 2)
        self.assertEqual(meta["prereq"], ["x-u1", "x-u2"])
        self.assertEqual(meta["practice"], [1, 2, 30])
        self.assertEqual(meta["objectives"], ["one", "two: with a colon"])
        self.assertEqual(meta["labs"], [])
        self.assertEqual(body, "Body\n")

    def test_frontmatter_errors(self):
        for bad in ("no front matter\n", "---\nid: x\n", "---\nminutes: abc\n---\nx\n"):
            with self.assertRaises(ValueError):
                loader.parse_frontmatter(bad)

    def test_split_quiz(self):
        lesson, quiz = loader.split_quiz("Theory\n\n## Quiz\n\n1. Question?\n")
        self.assertEqual(lesson, "Theory\n")
        self.assertEqual(quiz, "1. Question?")
        self.assertEqual(loader.split_quiz("Theory\n\n## Quiz extras\n")[1], "")
        self.assertEqual(loader.split_quiz("Theory\n\n## Kuis\n")[1], "")  # only the English heading is reserved

    def test_parse_quiz(self):
        md = ("1. Question one\n   - [ ] wrong :: why it is wrong\n   - [x] right :: why it is right\n   - [ ] plain\n"
              "   > General explanation.\n\n"
              "2. Question two\n   continued\n   - [x] use std::vector :: ok\n   - [x] b :: y\n   - [ ] c :: z\n")
        q1, q2 = loader.parse_quiz(md)
        self.assertEqual([o["ok"] for o in q1["options"]], [False, True, False])
        self.assertEqual(q1["options"][0]["why"], "why it is wrong")
        self.assertEqual(q1["options"][2]["why"], "")
        self.assertEqual(q1["explain"], "General explanation.")
        self.assertFalse(q1["multi"])
        self.assertEqual(q2["q"], "Question two continued")
        self.assertTrue(q2["multi"])
        self.assertEqual(q2["options"][0]["t"], "use std::vector")  # '::' without spaces is not a separator


class ContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.errors, cls.warnings, cls.stats = loader.validate()
        cls.single = [q for u in loader.all_units() for q in u["quiz"] if not q["multi"]]

    def test_validator_is_clean(self):
        self.assertEqual(self.errors, [], "\n".join(self.errors))
        self.assertEqual(self.warnings, [])

    def test_every_use_case_is_taught(self):
        self.assertGreaterEqual(self.stats["use_cases"], 116)
        self.assertEqual(self.stats["covered"], self.stats["use_cases"])

    def test_quiz_shape(self):
        for u in loader.all_units():
            self.assertGreaterEqual(len(u["quiz"]), 3, u["id"])
            for n, q in enumerate(u["quiz"], 1):
                tag = "%s Q%d" % (u["id"], n)
                texts = [o["t"] for o in q["options"]]
                self.assertEqual(len(texts), len(set(texts)), tag + ": duplicate options")
                self.assertTrue(all(o["why"] for o in q["options"]), tag + ": option without explanation")

    def test_correct_answers_are_not_clustered_in_one_slot(self):
        pos = collections.Counter([o["ok"] for o in q["options"]].index(True) for q in self.single)
        self.assertLess(max(pos.values()) / float(len(self.single)), 0.40, dict(pos))

    def test_correct_answers_are_not_the_longest_option(self):
        # "pick the longest option" must not be a winning strategy
        ratios, longest = [], 0
        for q in self.single:
            ok = [len(o["t"]) for o in q["options"] if o["ok"]][0]
            bad = [len(o["t"]) for o in q["options"] if not o["ok"]]
            ratios.append(ok / (sum(bad) / float(len(bad))))
            longest += 1 if ok > max(bad) else 0
        self.assertLess(statistics.mean(ratios), 1.15)
        self.assertLess(sum(1 for r in ratios if r > 1.5) / float(len(ratios)), 0.05)
        self.assertLess(longest / float(len(ratios)), 0.45, "the correct option is the strictly longest one too often")

    def test_no_credentials_or_unknown_urls_in_content(self):
        files = [os.path.join(loader.UNITS_DIR, f) for f in os.listdir(loader.UNITS_DIR) if f.endswith(".md")]
        files += [os.path.join(loader.ADIR, f) for f in ("glossary.json", "commands.json", "course.json")]
        cred = re.compile(r"(?i)\b(password|passwd|kata sandi)\b\s*[:=]\s*(?![<{$\[])\S+")
        allowed = {"host", "<host", "172.16.1.1", "127.0.0.1"}
        for path in files:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            self.assertIsNone(cred.search(text), path)
            self.assertIsNone(re.search(r"BEGIN [A-Z ]*(PRIVATE KEY|CERTIFICATE)", text), path)
            for m in re.finditer(r"https?://([^/\s:)>\"'`]+)", text):
                self.assertIn(m.group(1), allowed, "%s: unexpected URL %r" % (path, m.group(0)))


def _load_server():
    spec = importlib.util.spec_from_file_location("ncp_ui_server", os.path.join(ROOT, "ui", "server.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = _load_server()
        cls.httpd = cls.srv.ThreadingHTTPServer(("127.0.0.1", 0), cls.srv.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(5)

    def get(self, path, token=None, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        headers = {}
        if token:
            headers["X-Token"] = token
        if host:
            headers["Host"] = host
        conn.request("GET", path, headers=headers)
        resp = conn.getresponse()
        body = resp.read()
        conn.close()
        return resp.status, resp.getheader("Content-Type", ""), body

    def test_index_gets_the_session_token(self):
        status, ctype, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        self.assertNotIn(b"__TOKEN__", body)
        self.assertIn(self.srv.TOKEN.encode(), body)

    def test_api_needs_the_token(self):
        for path in ("/api/academy/course", "/api/academy/unit?id=d1-u1", "/api/lab/status", "/api/topologies"):
            self.assertEqual(self.get(path)[0], 401, path)
            self.assertEqual(self.get(path, token="salah")[0], 401, path)
        status, _, body = self.get("/api/academy/course", token=self.srv.TOKEN)
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(json.loads(body)["modules"]), 6)

    def test_unit_endpoint_and_bad_ids(self):
        tok = self.srv.TOKEN
        status, _, body = self.get("/api/academy/unit?id=d3-u3", token=tok)
        self.assertEqual(status, 200)
        unit = json.loads(body)
        self.assertGreaterEqual(len(unit["quiz"]), 3)
        self.assertTrue(unit["md"].strip())
        for bad in ("../server", "nope-u1", "D1-U1", ""):
            self.assertEqual(self.get("/api/academy/unit?id=" + bad, token=tok)[0], 400, bad)
        self.assertEqual(self.get("/api/academy/guide?name=../ui", token=tok)[0], 400)

    def test_static_files_and_path_traversal(self):
        status, ctype, _ = self.get("/static/js/app.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", ctype)
        for bad in ("/static/../server.py", "/static//etc/passwd", "/static/", "/static/js/nope.js"):
            self.assertEqual(self.get(bad)[0], 404, bad)

    def test_foreign_host_header_is_rejected(self):
        self.assertEqual(self.get("/", host="evil.example")[0], 403)


if __name__ == "__main__":
    unittest.main()
