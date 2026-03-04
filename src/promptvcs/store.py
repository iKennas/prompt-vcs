import hashlib
import json
import time
from pathlib import Path


class Store:
    """Content-addressed prompt store.

    Layout:
        .pvcs/objects/<sha>      raw prompt text
        .pvcs/refs/<name>.json   ordered list of commit records
    """

    def __init__(self, root="."):
        self.root = Path(root) / ".pvcs"
        self.objects = self.root / "objects"
        self.refs = self.root / "refs"

    def _ensure(self):
        self.objects.mkdir(parents=True, exist_ok=True)
        self.refs.mkdir(parents=True, exist_ok=True)

    def _ref_path(self, name):
        return self.refs / f"{name}.json"

    def history(self, name):
        path = self._ref_path(name)
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def commit(self, name, text, message=""):
        self._ensure()
        sha = hashlib.sha1(text.encode("utf-8")).hexdigest()
        history = self.history(name)
        if history and history[-1]["sha"] == sha:
            return None  # nothing changed
        (self.objects / sha).write_text(text, encoding="utf-8")
        record = {
            "sha": sha,
            "message": message,
            "time": int(time.time()),
            "parent": history[-1]["sha"] if history else None,
        }
        history.append(record)
        self._ref_path(name).write_text(
            json.dumps(history, indent=2), encoding="utf-8"
        )
        return record

    def read(self, sha):
        return (self.objects / sha).read_text(encoding="utf-8")

    def resolve(self, name, rev):
        """Resolve HEAD, HEAD~N or a (short) sha to a full sha."""
        history = self.history(name)
        if not history:
            raise KeyError(f"no history for {name!r}")
        if rev == "HEAD":
            return history[-1]["sha"]
        if rev.startswith("HEAD~"):
            back = int(rev[5:])
            idx = len(history) - 1 - back
            if idx < 0:
                raise KeyError(f"{rev} is before the first commit")
            return history[idx]["sha"]
        for rec in history:
            if rec["sha"].startswith(rev):
                return rec["sha"]
        raise KeyError(f"unknown revision {rev!r}")
