"""Tests for atomic save.json handling, corruption recovery, and stage progression."""
import json
from pathlib import Path

from dora.audio import STAGE_MELODIES, AudioManager, _make_wav_bytes, _synth_notes, _synth_sweep
from dora.save_system import SaveSystem
from dora.settings_manager import SettingsManager
from dora.stages import STAGES, stage_for_distance


def test_save_system_roundtrip_and_unlocks(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    sys1 = SaveSystem(save_path)
    assert sys1.unlocked_stages == [0]
    assert sys1.high_score == 0

    is_record = sys1.record_run(score=1200, distance_m=450.0, coins=25)
    assert is_record is True
    assert sys1.unlock_stage(1) is True
    assert sys1.unlock_stage(1) is False
    # All 14 biomes (including the last biome, index 13) must persist properly
    last_idx = len(STAGES) - 1
    assert sys1.unlock_stage(last_idx) is True

    sys2 = SaveSystem(save_path)
    assert sys2.high_score == 1200
    assert sys2.best_distance == 450.0
    assert sys2.total_coins == 25
    assert sys2.unlocked_stages == [0, 1, last_idx]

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
    from dora.stages import LOOP_SEGMENT_M, LOOP_START_DISTANCE_M

    for s in STAGES:
        idx, loop_cnt, mult = stage_for_distance(s.unlock_m + 1.0)
        assert idx == s.index
        assert loop_cnt == 0
        assert mult == s.difficulty_mult

    # After all 14 biomes (5000m+), loops biomes 2..14 (indices 1..13) with +10% per loop
    idx, loop_cnt, mult = stage_for_distance(LOOP_START_DISTANCE_M + 10.0)
    assert idx == 1
    assert loop_cnt == 1
    assert abs(mult - STAGES[1].difficulty_mult * 1.10) < 1e-6

    loop_len = LOOP_SEGMENT_M * (len(STAGES) - 1)
    idx2, loop_cnt2, mult2 = stage_for_distance(LOOP_START_DISTANCE_M + loop_len + 10.0)
    assert idx2 == 1
    assert loop_cnt2 == 2
    assert abs(mult2 - STAGES[1].difficulty_mult * 1.20) < 1e-6


def test_settings_reset_does_not_touch_save_json(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    cfg_path = tmp_path / "settings.json"
    sv = SaveSystem(save_path)
    sv.record_run(score=2500, distance_m=1100.0, coins=77)
    sv.unlock_stage(2)

    sm = SettingsManager(cfg_path)
    sm.set_working("graphics", "mode", "modern")
    sm.set_working("audio", "master", 30)
    assert sm.is_dirty() is True
    sm.cancel()
    assert sm.is_dirty() is False
    assert sm.saved["graphics"]["mode"] == "retro8"

    sm.set_working("gameplay", "difficulty", "hard")
    sm.apply()
    assert sm.saved["gameplay"]["difficulty"] == "hard"

    # Reset settings defaults must NEVER modify save.json
    sm.reset_defaults()
    assert sm.saved["gameplay"]["difficulty"] == "normal"

    sv_reloaded = SaveSystem(save_path)
    assert sv_reloaded.high_score == 2500
    assert sv_reloaded.best_distance == 1100.0
    assert sv_reloaded.total_coins == 77
    assert sv_reloaded.unlocked_stages == [0, 1, 2] or sv_reloaded.unlocked_stages == [0, 2]


def test_settings_corrupt_json_and_audio_procedural(tmp_path: Path) -> None:
    cfg_path = tmp_path / "settings.json"
    cfg_path.write_text("{corrupt", encoding="utf-8")
    sm = SettingsManager(cfg_path)
    assert (tmp_path / "settings.json.corrupt.bak").is_file()
    assert sm.saved["graphics"]["mode"] == "retro8"

    # Procedural audio synth produces valid RIFF WAV buffers for all stages & SFX
    for stage_id, (notes, wtype) in STAGE_MELODIES.items():
        buf = _make_wav_bytes(_synth_notes(notes, wtype))
        assert buf.getvalue()[:4] == b"RIFF", f"Bad WAV for {stage_id}"
    sfx_buf = _make_wav_bytes(_synth_sweep(260, 620, 0.1, "square"))
    assert sfx_buf.getvalue()[:4] == b"RIFF"

    # AudioManager never crashes even without mixer device; mute preserves stored volume
    audio = AudioManager(assets_dir=tmp_path)
    audio.apply_settings({"master": 40, "music": 50, "sfx": 60, "mute": True})
    assert audio.muted is True
    assert audio.master == 0.4
    audio.play_music("jungle")
    audio.play_sfx("jump", "sfx")
