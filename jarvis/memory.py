"""Persistent JSON key/value memory for the agent."""

import json
import os
import tempfile


class JsonMemory:
    """A tiny JSON-file memory. Writes are atomic (temp file + rename)."""

    def __init__(self, path: str = ".jarvis-memory.json") -> None:
        self.path = path
        self._data = self._load()

    def _load(self) -> dict:
        if not os.path.exists(self.path):
            return {}
        with open(self.path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise ValueError(f"Memory file {self.path} must contain a JSON object.")
        return data

    def _save(self) -> None:
        directory = os.path.dirname(os.path.abspath(self.path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2, sort_keys=True)
                fh.write("\n")
            os.replace(tmp_path, self.path)
        except BaseException:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

    def remember(self, key: str, value: str) -> str:
        self._data[key] = value
        self._save()
        return f"saved {key!r}"

    def recall(self, key: str) -> str:
        if key not in self._data:
            return f"nothing remembered for {key!r}"
        return str(self._data[key])

    def forget(self, key: str) -> str:
        if key in self._data:
            del self._data[key]
            self._save()
            return f"forgot {key!r}"
        return f"nothing remembered for {key!r}"

    def all(self) -> dict:
        return dict(self._data)
