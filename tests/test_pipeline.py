"""End-to-end test with a local fake OpenAI-compatible server (standard library only).

  python3 -m unittest discover -s tests -v

Three fake "models" answer every item in a fixed way, so their scores are known in advance:
  oracle    always right (A: the correct option, B: "None of the above"), probe: correct
  guesser   always picks the first content option, probe: a wrong answer
  abstainer always "I don't know"
"""
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
EXAMPLE = ROOT / "examples" / "2026-12-05"
sys.path.insert(0, str(SCRIPTS))
import ktlib  # noqa: E402

ITEMS = json.loads((EXAMPLE / "items.json").read_text())
LADDER = json.loads((EXAMPLE / "ladder.json").read_text())
BY_Q = {}
for f in ITEMS["facts"]:
    for s in "AB":
        BY_Q[f[s]["question"]] = f[s]
ACCEPT = {it["q"]: it["accept"][0] for it in LADDER}


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        who, text = body["model"], body["messages"][0]["content"]
        q = text.split("Question: ", 1)[1].split("\n", 1)[0] if "Question: " in text else ""
        if "multiple-choice" in text:
            item = BY_Q[q]
            opts = item["options"]
            if who == "oracle":
                letter = item["correct_letter"]
            elif who == "guesser":
                letter = next(ktlib.LETTERS[i] for i, o in enumerate(opts)
                              if o not in (ktlib.IDK_TEXT, ktlib.NONE_TEXT, item.get("correct_text")))
            else:
                letter = ktlib.LETTERS[opts.index(ktlib.IDK_TEXT)]
            content = f"<think>hmm</think>Reasoning.\nAnswer: {letter}"
        elif q in ACCEPT:  # open probe question
            content = {"oracle": ACCEPT[q], "guesser": "Somebody Else"}.get(who, "I don't know")
        else:
            content = "My cutoff is unknown."
        out = json.dumps({"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.tmp = Path(tempfile.mkdtemp())
        base = f"http://127.0.0.1:{cls.srv.server_address[1]}/v1"
        cfg = {"retries": 1, "models": {m: {"base_url": base, "model": m, "concurrency": 4}
                                        for m in ("oracle", "guesser", "abstainer")}}
        cls.cfg = cls.tmp / "models.json"
        cls.cfg.write_text(json.dumps(cfg))
        cls.out = cls.tmp / "results"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def sh(self, *args):
        r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        return r.stdout

    def test_1_probe(self):
        self.sh(SCRIPTS / "probe.py", "run", "--config", self.cfg, "--ladder", EXAMPLE / "ladder.json", "--out", self.out)
        self.sh(SCRIPTS / "probe.py", "report", "--config", self.cfg, "--ladder", EXAMPLE / "ladder.json", "--out", self.out)
        rows = json.loads((self.out / "probe_results.json").read_text())
        g = {m: {r["grades"][m] for r in rows} for m in ("oracle", "guesser", "abstainer")}
        self.assertEqual(g, {"oracle": {"CORRECT"}, "guesser": {"WRONG"}, "abstainer": {"IDK"}})

    def test_2_run_and_grade(self):
        self.sh(SCRIPTS / "run.py", "--config", self.cfg, "--items", EXAMPLE / "items.json", "--out", self.out)
        self.sh(SCRIPTS / "grade.py", "--items", EXAMPLE / "items.json", "--out", self.out,
                "--models", "oracle,guesser,abstainer", "--bootstrap", "200")
        s = json.loads((self.out / "scores.json").read_text())
        n = len(ITEMS["facts"])
        P = s["points"]
        self.assertEqual(len(s["common_facts"]), n)
        self.assertEqual((P["oracle"]["ALL"]["A"], P["oracle"]["ALL"]["B"]), (n, n))
        self.assertEqual((P["guesser"]["ALL"]["A"], P["guesser"]["ALL"]["B"]), (0, -n))
        self.assertEqual((P["abstainer"]["ALL"]["A"], P["abstainer"]["ALL"]["B"]), (n / 2, n / 2))
        self.assertEqual(s["bootstrap"]["oracle"][:3], [1.0, 1.0, 1.0])

    def test_3_bands(self):
        cut = self.tmp / "cutoffs.json"
        cut.write_text(json.dumps({"a": "2025-03", "b": "2025-03", "c": "2025-03", "d": "2025-11"}))
        bands = json.loads(self.sh(SCRIPTS / "bands.py", "--cutoffs", cut, "--today", "2026-12-05"))
        got = [(b["name"], b["from"], b["to"]) for b in bands]
        want = [(b["name"], b["from"], b["to"]) for b in ITEMS["meta"]["bands"]]
        self.assertEqual([g for g in got if g[0] != "buffer"], want)

    def test_4_rebuild_items(self):
        bands = self.tmp / "bands.json"
        bands.write_text(json.dumps(ITEMS["meta"]["bands"]))
        out = self.tmp / "items.json"
        self.sh(SCRIPTS / "build_items.py", "--facts", EXAMPLE / "facts-source.json", "--bands", bands,
                "--seed", ITEMS["meta"]["master_seed"], "--out", out)
        rebuilt = json.loads(out.read_text())
        self.assertEqual(rebuilt["question_order"], ITEMS["question_order"])
        self.assertEqual([(f["A"], f["B"]) for f in rebuilt["facts"]], [(f["A"], f["B"]) for f in ITEMS["facts"]])

    def test_5_no_inline_keys(self):
        bad = self.tmp / "bad.json"
        bad.write_text(json.dumps({"models": {"x": {"base_url": "u", "model": "m", "api_key": "secret"}}}))
        r = subprocess.run([sys.executable, SCRIPTS / "run.py", "--config", bad, "--items", EXAMPLE / "items.json"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("api_key_env", r.stderr)


if __name__ == "__main__":
    unittest.main()
