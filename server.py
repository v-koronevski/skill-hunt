#!/usr/bin/env python3
"""Static file server for the viz folder plus a tiny shared leaderboard API.

GET  /api/scores  -> top 20 entries, best score first
POST /api/scores  -> {name, score, time, career, win, kills}; returns {id, rank}
Scores are kept in scores.json next to this file.
"""
import json
import os
import re
import sys
import threading
import time
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, "scores.json")
LOCK = threading.Lock()
KEEP = 200
NAME_RE = re.compile(r"[^\w .\-']", re.UNICODE)


def load():
    try:
        with open(DB, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save(rows):
    tmp = DB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
    os.replace(tmp, DB)


def clean(body):
    name = NAME_RE.sub("", str(body.get("name", ""))).strip()[:16] or "Anonymous"
    try:
        score = int(body.get("score", 0))
        secs = float(body.get("time", 0))
        career = int(body.get("career", 0))
        kills = int(body.get("kills", 0))
    except (TypeError, ValueError):
        return None
    if not (0 <= score <= 10_000_000 and 0 <= secs <= 36_000 and 0 <= career <= 3 and 0 <= kills <= 1_000_000):
        return None
    return {"id": uuid.uuid4().hex[:12], "name": name, "score": score, "time": round(secs),
            "career": career, "win": bool(body.get("win")), "kills": kills, "ts": int(time.time())}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def _json(self, code, obj):
        raw = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/scores":
            with LOCK:
                rows = load()
            return self._json(200, rows[:20])
        if self.path.split("?")[0].endswith((".json", ".py", ".tmp")):
            return self.send_error(404)
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/scores":
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            n = 0
        if not 0 < n <= 2048:
            return self._json(400, {"error": "bad length"})
        try:
            body = json.loads(self.rfile.read(n))
        except ValueError:
            return self._json(400, {"error": "bad json"})
        entry = clean(body) if isinstance(body, dict) else None
        if not entry:
            return self._json(400, {"error": "bad entry"})
        with LOCK:
            rows = load()
            rows.append(entry)
            rows.sort(key=lambda r: (-r["score"], r["time"]))
            rows = rows[:KEEP]
            save(rows)
            rank = next((i + 1 for i, r in enumerate(rows) if r["id"] == entry["id"]), None)
        return self._json(200, {"id": entry["id"], "rank": rank})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3001
    print(f"Serving {ROOT} on 0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
