"""Tests for enhanced procedural audio/SFX and detailed obstacle art (cactus, fallen tree, etc.)."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora.audio import (
    STAGE_BASSLINES,
    STAGE_MELODIES,
    AudioManager,
    _make_wav_bytes,
    _synth_growl,
    _synth_music,
)
from dora.obstacles import OBSTACLE_SPECS
from dora.sprites import obstacles_art
from dora.sprites.loader import SpriteLoader
from dora.stages import STAGES


def _count_opaque(surf: pygame.Surface) -> int:
    w, h = surf.get_size()
    return sum(1 for y in range(h) for x in range(w) if surf.get_at((x, y))[3] > 0)


def test_new_obstacles_registered_in_stages() -> None:
    assert "cactus" in OBSTACLE_SPECS
    assert "fallen_tree" in OBSTACLE_SPECS
    by_id = {s.id: s for s in STAGES}
    assert "cactus" in by_id["desert"].obstacles
    assert "cactus" in by_id["badlands"].obstacles
    assert "fallen_tree" in by_id["jungle"].obstacles
    assert "fallen_tree" in by_id["taiga"].obstacles
    assert "fallen_tree" in by_id["midnight"].obstacles


def test_all_obstacles_render_in_all_three_modes(tmp_path: Path) -> None:
    pygame.init()
    loader = SpriteLoader(tmp_path)

    for kind, (w, h, _esc, _elev, _col) in OBSTACLE_SPECS.items():
        r8 = loader.get_obstacle_sprite(kind, 1)
        assert r8 is not None and _count_opaque(r8) > 15, f"Empty retro8 obstacle: {kind}"

        c16 = loader.get_classic16_obstacle_sprite(kind, w, h)
        assert _count_opaque(c16) > 40, f"Empty classic16 obstacle: {kind}"
        assert c16.get_width() > r8.get_width()

        mod_surf = pygame.Surface((w * 4, h * 4), pygame.SRCALPHA)
        obstacles_art.draw_modern_obstacle(
            mod_surf, kind, pygame.Rect(w, h, w * 2, h * 2), scale=2.0, anim_time=0.5
        )
        assert _count_opaque(mod_surf) > 40, f"Empty modern obstacle: {kind}"


def test_layered_music_and_sfx_generate_valid_wav(tmp_path: Path) -> None:
    for stage_id in STAGE_MELODIES:
        assert stage_id in STAGE_BASSLINES
        buf = _make_wav_bytes(_synth_music(stage_id))
        assert buf.getvalue()[:4] == b"RIFF"
        assert len(buf.getvalue()) > 2000

    growl = _make_wav_bytes(_synth_growl(135, 68, 0.3, 0.2))
    assert growl.getvalue()[:4] == b"RIFF"

    audio = AudioManager(assets_dir=tmp_path)
    for snd, expected_label in (
        ("land", "LAND"),
        ("lane_switch", "LANE"),
        ("shield_break", "SHIELD!"),
        ("fox_lunge", "CAUGHT!"),
        ("new_record", "RECORD!"),
        ("game_over", "GAME OVER"),
    ):
        audio.play_sfx(snd, "sfx")
        assert audio.last_visual_indicator == expected_label

    # Ambient cues never raise even without hardware audio device
    for stage in STAGES:
        audio.play_ambient(stage.id)
