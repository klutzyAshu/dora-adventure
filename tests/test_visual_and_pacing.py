"""Tests for rich power-up textures, gentle speed pacing, obstacle spacing, and scary vibes."""
import os
import random

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.background import BackgroundRenderer
from dora.obstacles import ObstacleSpawner
from dora.powerups import PowerUpManager
from dora.renderer import _get_vignette
from dora.stages import STAGES, get_stage


def test_powerup_textures_unique_and_detailed_all_modes() -> None:
    pygame.init()
    pm = PowerUpManager()
    for mode in ("retro8", "classic16", "modern"):
        seen_blobs = set()
        for kind in settings.POWERUP_TYPES:
            surf = pygame.Surface((48, 48), pygame.SRCALPHA)
            pm.draw_icon(surf, kind, 24, 24, 14, mode=mode)
            blob = pygame.image.tobytes(surf, "RGBA")
            assert blob not in seen_blobs, f"Duplicate power-up texture for {kind} in {mode}"
            seen_blobs.add(blob)
            opaque = sum(1 for y in range(48) for x in range(48) if surf.get_at((x, y))[3] > 0)
            assert opaque > 400
    # Verify world draw with halo + orbiting sparkles works
    surf = pygame.Surface((960, 540))
    for i, kind in enumerate(settings.POWERUP_TYPES):
        pm.spawn_powerup(100.0 + i * 25.0, i % 2, kind)
    pm.draw(surf, 3.0, 3.0, mode="modern")
    pygame.quit()


def test_gentle_start_and_smooth_speed_cap() -> None:
    assert settings.DIFFICULTIES["easy"]["start_speed"] < settings.DIFFICULTIES["normal"]["start_speed"]
    assert settings.DIFFICULTIES["normal"]["start_speed"] <= 105.0
    assert settings.SPEED_RAMP_PER_SEC <= 2.0
    assert settings.MAX_SCROLL_SPEED <= 200.0
    assert settings.SPECIAL_BOOST_SPEED_MULT <= 1.5


def test_spawner_gentle_opening_and_cross_window_spacing() -> None:
    spawner = ObstacleSpawner(rng=random.Random(7))
    stage = STAGES[0]
    for _ in range(40):
        spawner.update(0.25, 110.0, gap_multiplier=1.15, stage=stage)
    assert spawner.windows_spawned > 0
    # Check no overlapping obstacles remain on the same lane
    by_lane = {0: [], 1: []}
    for o in spawner.obstacles:
        by_lane[o.lane].append(o)
    for lane, obs_list in by_lane.items():
        obs_list.sort(key=lambda o: o.x)
        for i in range(1, len(obs_list)):
            gap = obs_list[i].x - (obs_list[i - 1].x + obs_list[i - 1].width)
            assert gap >= 120.0, f"Tight same-lane gap {gap} on lane {lane}"


def test_scary_biomes_and_vignette_render() -> None:
    pygame.init()
    bg = BackgroundRenderer()
    surf = pygame.Surface((960, 540))
    for stage_id in ("swamp", "midnight", "nether", "lush_caves", "the_end"):
        stage = next(s for s in STAGES if s.id == stage_id)
        for t_step in (0.05, 0.1, 0.5):
            bg.update(t_step, 120.0)
            bg.draw(surf, stage, mode="modern", low_end=False, reduced_motion=False)
            bg.draw_foreground(surf, stage, mode="modern", low_end=False, reduced_motion=False)
    vig_dark = _get_vignette((960, 540), "dark", 3)
    vig_danger = _get_vignette((960, 540), "danger", 3)
    assert vig_dark.get_at((0, 0))[3] > 60
    assert vig_dark.get_at((480, 270))[3] == 0
    assert vig_danger.get_at((0, 0))[0] > vig_dark.get_at((0, 0))[0]
    pygame.quit()
