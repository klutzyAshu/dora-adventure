"""Atomic progression persistence (save.json) with corruption recovery."""
from __future__ import annotations

import json
import logging
import os
import shutil
from pathlib import Path
from typing import Dict, List

from dora import settings
from dora.stages import STAGES

logger = logging.getLogger(__name__)

DEFAULT_SAVE: Dict[str, object] = {
    "high_score": 0,
    "best_distance": 0.0,
    "total_coins": 0,
    "unlocked_stages": [0],
}


def atomic_write_json(path: Path, data: Dict[str, object]) -> None:
    """Write JSON atomically using a .tmp file and os.replace."""
    os.makedirs(path.parent, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)


def safe_load_json(path: Path) -> Dict[str, object] | None:
    """Load JSON safely; rename corrupt files to *.corrupt.bak and return None."""
    if not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("Top-level JSON must be an object")
        return data
    except Exception as exc:
        bak_path = path.with_suffix(path.suffix + ".corrupt.bak")
        try:
            shutil.move(str(path), str(bak_path))
        except OSError:
            pass
        logger.warning("Corrupted JSON at %s (%s). Backed up to %s.", path, exc, bak_path)
        return None


class SaveSystem:
    """Stores high_score, best_distance, total_coins, and unlocked_stages."""

    def __init__(self, path: Path = settings.SAVE_PATH) -> None:
        self.path = Path(path)
        self.high_score: int = 0
        self.best_distance: float = 0.0
        self.total_coins: int = 0
        self.unlocked_stages: List[int] = [0]
        self.load()

    def load(self) -> None:
        data = safe_load_json(self.path)
        if data is None:
            self._apply_defaults()
            self.save()
            return
        try:
            self.high_score = max(0, int(data.get("high_score", 0)))
        except (TypeError, ValueError):
            self.high_score = 0
        try:
            self.best_distance = max(0.0, float(data.get("best_distance", 0.0)))
        except (TypeError, ValueError):
            self.best_distance = 0.0
        try:
            self.total_coins = max(0, int(data.get("total_coins", 0)))
        except (TypeError, ValueError):
            self.total_coins = 0

        raw_stages = data.get("unlocked_stages", [0])
        if isinstance(raw_stages, list):
            max_stages = len(STAGES)
            cleaned = sorted({
                int(s) for s in raw_stages
                if isinstance(s, (int, float)) and not isinstance(s, bool) and 0 <= int(s) < max_stages
            })
            self.unlocked_stages = cleaned if 0 in cleaned else [0] + cleaned
        else:
            self.unlocked_stages = [0]

    def _apply_defaults(self) -> None:
        self.high_score = int(DEFAULT_SAVE["high_score"])
        self.best_distance = float(DEFAULT_SAVE["best_distance"])
        self.total_coins = int(DEFAULT_SAVE["total_coins"])
        self.unlocked_stages = list(DEFAULT_SAVE["unlocked_stages"])

    def to_dict(self) -> Dict[str, object]:
        return {
            "high_score": self.high_score,
            "best_distance": round(self.best_distance, 1),
            "total_coins": self.total_coins,
            "unlocked_stages": sorted(set(self.unlocked_stages)),
        }

    def save(self) -> None:
        atomic_write_json(self.path, self.to_dict())

    def unlock_stage(self, stage_index: int) -> bool:
        if 0 <= stage_index < len(STAGES) and stage_index not in self.unlocked_stages:
            self.unlocked_stages.append(stage_index)
            self.unlocked_stages.sort()
            self.save()
            return True
        return False

    def record_run(self, score: int, distance_m: float, coins: int) -> bool:
        """Persist end-of-run stats. Returns True if a new high score was set."""
        new_record = score > self.high_score
        if new_record:
            self.high_score = int(score)
        if distance_m > self.best_distance:
            self.best_distance = float(distance_m)
        if coins > 0:
            self.total_coins += int(coins)
        self.save()
        return new_record
