"""Tests for random biome selection, biome-change slowdown, and upgraded models."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.game import Game
from dora.save_system import SaveSystem
from dora.settings_manager import SettingsManager
from dora.sprites.minecraft_skin import build_builtin_skin, extract_skin_parts, render_minecraft_player_surface
from dora.stages import STAGES


def _make_game(tmp_path: Path) -> Game:
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.settings_mgr = SettingsManager(tmp_path / "settings.json")
    game.save_sys = SaveSystem(tmp_path / "save.json")
    game._apply_live_settings(resize_display=False)
    return game


def test_random_start_biome_and_no_back_to_back_repeat(tmp_path: Path) -> None:
    game = _make_game(tmp_path)
    seen = set()
    prev = game.stage_index
    for _ in range(len(STAGES)):
        game.start_new_run()  # None -> random biome!
        assert game.distance_px == 0.0
        assert game.biomes_visited == 0
        assert game.biome_slowdown_timer == 0.0
        assert game.stage_index != prev, "Random start should not repeat previous biome immediately"
        seen.add(game.stage_index)
        prev = game.stage_index
    # Across a full cycle of runs, many distinct biomes should be selected (shuffle bag covers all!)
    assert len(seen) >= len(STAGES) - 2
    pygame.quit()


def test_biome_change_blends_seamlessly_without_slowdown(tmp_path: Path) -> None:
    game = _make_game(tmp_path)
    game.start_new_run(0)
    assert game.state == Game.STATE_PLAYING

    # Run a few frames to establish normal baseline speed
    for _ in range(5):
        game.update(0.016)
    normal_speed = game.scroll_speed
    assert normal_speed > 100.0
    assert game.biome_slowdown_timer == 0.0

    # Trigger biome transition -> stays PLAYING, zero slowdown, crossfade starts smoothly
    prev_biome = game.stage_index
    game.force_distance(settings.BIOME_SEGMENT_M + 10.0)
    assert game.stage_index != prev_biome
    assert game.biomes_visited == 1
    assert game.biome_slowdown_timer == 0.0
    assert game.state == Game.STATE_PLAYING
    assert game.bg.prev_stage is not None
    assert game.bg.crossfade_t == 0.0

    # Render active frame mid-crossfade with non-blocking biome banner
    game.render()

    # Next frame must keep full speed or faster (never slowed down or paused)
    game.update(0.016)
    assert game.state == Game.STATE_PLAYING
    assert game.scroll_speed >= normal_speed, f"Unexpected slowdown: {game.scroll_speed} vs {normal_speed}"
    assert 0.0 < game.bg.crossfade_t < 1.0

    # Advance past blend window -> crossfade completes smoothly
    for _ in range(int(settings.BIOME_BLEND_DURATION / 0.04) + 5):
        game.update(0.04)
    assert game.bg.crossfade_t == 1.0
    assert game.bg.prev_stage is None
    assert game.scroll_speed > normal_speed
    pygame.quit()


def test_upgraded_minecraft_fox_hoodie_and_dora_mc_models() -> None:
    pygame.init()
    for skin_id in ("fox_hoodie", "dora_mc"):
        parts = extract_skin_parts(build_builtin_skin(skin_id), skin_id=skin_id)
        for state in ("RUN", "JUMP", "SLIDE", "FALL", "HIT", "LAND"):
            spr = render_minecraft_player_surface(parts, state, frame_idx=1, scale=2.0, show_overlay=True)
            assert spr.get_width() > 20 and spr.get_height() > 20
            w, h = spr.get_size()
            opaque = sum(1 for y in range(h) for x in range(w) if spr.get_at((x, y))[3] > 0)
            assert opaque > 150
    pygame.quit()
