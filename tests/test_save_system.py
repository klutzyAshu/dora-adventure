"""Tests for atomic save.json handling, corruption recovery, and stage progression."""
import json
from pathlib import Path

from save_system import SaveSystem
from stages import STAGES, stage_for_distance


def test_save_system_roundtrip_and_unlocks(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    sys1 = SaveSystem(save_path)
    assert sys1.unlocked_stages == [0]
    assert sys1.high_score == 0

    is_record = sys1.record_run(score=1200, distance_m=450.0, coins=25)
    assert is_record is True
    assert sys1.unlock_stage(1) is True
    assert sys1.unlock_stage(1) is False

    sys2 = SaveSystem(save_path)
    assert sys2.high_score == 1200
    assert sys2.best_distance == 450.0
    assert sys2.total_coins == 25
    assert sys2.unlocked_stages == [0, 1]

    # Lower score does not overwrite high score, coins accumulate
    assert sys2.record_run(score=300, distance_m=100.0, coins=10) is False
    assert sys2.high_score == 1200
    assert sys2.best_distance == 450.0
    assert sys2.total_coins == 35


def test_save_system_corrupt_json_backup(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    save_path.write_text("{not valid json!!!", encoding="utf-8")

    sys1 = SaveSystem(save_path)
    assert sys1.high_score == 0
    assert sys1.unlocked_stages == [0]
    bak_path = tmp_path / "save.json.corrupt.bak"
    assert bak_path.is_file()
    # Fresh valid JSON written back
    data = json.loads(save_path.read_text(encoding="utf-8"))
    assert data["unlocked_stages"] == [0]


def test_stage_progression_and_looping() -> None:
    for s in STAGES:
        idx, loop_cnt, mult = stage_for_distance(s.unlock_m + 1.0)
        assert idx == s.index
        assert loop_cnt == 0
        assert mult == s.difficulty_mult

    # After stage 6 (3700m+), loops stages 2..6 (indices 1..5) with +10% per loop
    idx, loop_cnt, mult = stage_for_distance(3700.0 + 10.0)
    assert idx == 1
    assert loop_cnt == 1
    assert abs(mult - STAGES[1].difficulty_mult * 1.10) < 1e-6

    idx2, loop_cnt2, mult2 = stage_for_distance(3700.0 + 600.0 * 5 + 10.0)
    assert idx2 == 1
    assert loop_cnt2 == 2
    assert abs(mult2 - STAGES[1].difficulty_mult * 1.20) < 1e-6
