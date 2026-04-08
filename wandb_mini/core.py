import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

RUNS_DIR = Path.home() / ".wandb_mini" / "runs"

_active_run: Optional["Run"] = None


class Run:
    def __init__(self, project: str, name: Optional[str], config: Dict[str, Any]):
        self.id = uuid.uuid4().hex[:8]
        self.project = project
        self.name = name or self.id
        self.config = config
        self.created_at = time.time()
        self._history = []

        self._run_dir = RUNS_DIR / project / self.id
        self._run_dir.mkdir(parents=True, exist_ok=True)

        self._save_meta()
        print(f"[wandb-mini] Run started: {self.project}/{self.name} (id={self.id})")
        print(f"[wandb-mini] Run dir: {self._run_dir}")

    def _save_meta(self):
        meta = {
            "id": self.id,
            "project": self.project,
            "name": self.name,
            "config": self.config,
            "created_at": self.created_at,
        }
        (self._run_dir / "meta.json").write_text(json.dumps(meta, indent=2))

    def log(self, metrics: Dict[str, Any]):
        step = len(self._history)
        entry = {"step": step, "timestamp": time.time(), **metrics}
        self._history.append(entry)
        with open(self._run_dir / "history.jsonl", "a") as f:
            f.write(json.dumps(entry) + "\n")

    def finish(self):
        summary = {
            "id": self.id,
            "project": self.project,
            "name": self.name,
            "config": self.config,
            "created_at": self.created_at,
            "finished_at": time.time(),
            "steps": len(self._history),
        }
        (self._run_dir / "summary.json").write_text(json.dumps(summary, indent=2))
        print(f"[wandb-mini] Run finished: {self.project}/{self.name}")


def init(
    project: str = "default",
    name: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Run:
    global _active_run
    _active_run = Run(project=project, name=name, config=config or {})
    return _active_run


def log(metrics: Dict[str, Any]):
    if _active_run is None:
        raise RuntimeError("No active run. Call wandb_mini.init() first.")
    _active_run.log(metrics)


def finish():
    global _active_run
    if _active_run is None:
        raise RuntimeError("No active run. Call wandb_mini.init() first.")
    _active_run.finish()
    _active_run = None


def get_run() -> Optional[Run]:
    return _active_run
