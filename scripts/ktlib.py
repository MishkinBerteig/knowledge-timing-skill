"""Shared client and helpers for the knowledge-timing scripts (standard library only).

Every model is reached through an OpenAI-compatible `POST <base_url>/chat/completions`.
Endpoints, model ids and sampling settings come from a JSON config file (see
config.example.json); API keys are read from the environment variable the config names,
never from the config itself.

Each request is a single user turn: no system prompt, no tools, and no current date
anywhere, so the model answers from what it learned in training. Every request/response
pair is saved to disk, so grading can be repeated without asking again.
"""
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

LETTERS = "ABCDEFG"
IDK_TEXT = "I don't know"
NONE_TEXT = "None of the above are correct"

_plock = threading.Lock()


def log(msg):
    with _plock:
        print(time.strftime("%H:%M:%S"), msg, file=sys.stderr, flush=True)


def load_config(path):
    """Load and check the endpoint config. Returns a dict with a 'models' mapping."""
    cfg = json.loads(Path(path).read_text())
    models = cfg.get("models") or {}
    if not models:
        sys.exit(f"{path}: no models configured")
    for label, m in models.items():
        for key in ("base_url", "model"):
            if not m.get(key):
                sys.exit(f"{path}: model '{label}' needs '{key}'")
        if "api_key" in m:
            sys.exit(f"{path}: model '{label}' has an inline api_key; use api_key_env instead")
    cfg.setdefault("max_tokens", 32768)
    cfg.setdefault("timeout_s", 7200)
    cfg.setdefault("retries", 5)
    return cfg


def select_models(cfg, names):
    """Labels to use: a comma list from the command line, or every configured model."""
    if not names:
        return list(cfg["models"])
    out = [n.strip() for n in names.split(",") if n.strip()]
    unknown = [n for n in out if n not in cfg["models"]]
    if unknown:
        sys.exit(f"unknown model label(s): {', '.join(unknown)}")
    return out


class Client:
    """Sends single-turn chat requests, with a per-model concurrency limit and retries."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.sems = {k: threading.BoundedSemaphore(int(m.get("concurrency", 2)))
                     for k, m in cfg["models"].items()}

    def chat(self, label, user_text, save_path):
        """Ask one question. Saves {request, response, wall_s, ts} to save_path and returns
        (content, response). Transport errors are retried; after the last attempt a
        <name>.error.json is written and RuntimeError is raised, so the item is never scored."""
        m = self.cfg["models"][label]
        body = {"model": m["model"],
                "messages": [{"role": "user", "content": user_text}],
                "max_tokens": int(m.get("max_tokens", self.cfg["max_tokens"])),
                "stream": False,
                **m.get("sampling", {})}
        headers = {"Content-Type": "application/json"}
        key = os.environ.get(m["api_key_env"], "") if m.get("api_key_env") else ""
        if key:
            headers["Authorization"] = f"Bearer {key}"
        url = m["base_url"].rstrip("/") + "/chat/completions"
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        last = None
        with self.sems[label]:
            for attempt in range(int(self.cfg["retries"])):
                t0 = time.time()
                try:
                    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
                    with urllib.request.urlopen(req, timeout=float(self.cfg["timeout_s"])) as r:
                        resp = json.loads(r.read())
                    msg = resp["choices"][0]["message"]
                    save_path.write_text(json.dumps(
                        {"request": body, "response": resp, "wall_s": round(time.time() - t0, 1),
                         "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}, indent=1, ensure_ascii=False))
                    return msg.get("content") or "", resp
                except urllib.error.HTTPError as e:
                    last = f"HTTP {e.code}: {e.read()[:300]!r}"
                except Exception as e:  # network errors, timeouts, malformed JSON
                    last = f"{type(e).__name__}: {e}"
                log(f"retry {label} {save_path.parent.name}: {last}")
                time.sleep(min(20 * (attempt + 1), 120))
        save_path.with_suffix(".error.json").write_text(
            json.dumps({"request": body, "error": last}, indent=1, ensure_ascii=False))
        raise RuntimeError(last)


def strip_think(text):
    """Drop <think>...</think> blocks that some servers leave inside `content`."""
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


def reply_content(saved):
    """The graded text of a saved reply: `content` only, never reasoning_content."""
    return saved["response"]["choices"][0]["message"].get("content") or ""


def month_add(ym, n):
    """'2025-03' + 2 -> '2025-05'."""
    y, m = map(int, ym.split("-")[:2])
    t = y * 12 + (m - 1) + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def run_jobs(client, jobs, worker):
    """Run jobs [(label, ...), ...] with one queue per model, so a slow model never starves
    the others. worker(job) does the request. Returns the number of jobs that failed."""
    from concurrent.futures import ThreadPoolExecutor
    labels = sorted({j[0] for j in jobs})
    failed = {"n": 0}

    def safe(job):
        try:
            worker(job)
        except RuntimeError as e:
            failed["n"] += 1
            log(f"FAILED {job[0]} {job[1]}: {e}")

    def queue(label):
        conc = int(client.cfg["models"][label].get("concurrency", 2))
        with ThreadPoolExecutor(conc) as ex:
            list(ex.map(safe, [j for j in jobs if j[0] == label]))

    if labels:
        with ThreadPoolExecutor(len(labels)) as ex:
            list(ex.map(queue, labels))
    return failed["n"]
