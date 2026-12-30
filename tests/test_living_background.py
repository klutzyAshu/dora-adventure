"""Tests for flowing wind ribbons, living biome backgrounds, foreground parallax, and boost lines."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora.background import BackgroundRenderer, _WIND_STYLES
from dora.graphics_manager import GraphicsManager
from dora.particles import ParticlePool
from dora.stages import STAGES


def test_every_biome_has_wind_style_and_renders_living_layers() -> None:
    pygame.init()
    bg = BackgroundRenderer()
    gfx = GraphicsManager()

    for stage in STAGES:
        assert stage.id in _WIND_STYLES, f"Missing wind style for biome {stage.id}"

    for mode in GraphicsManager.MODES:
        gfx.set_mode(mode)
        surf = gfx.get_render_surface((960, 540))
        for stage in STAGES:
            bg.update(0.05, 160.0)
            bg.draw(surf, stage, mode=mode, low_end=False, reduced_motion=False, boost_active=False)
            bg.draw_foreground(surf, stage, mode=mode, low_end=False, reduced_motion=False, boost_active=False)
            # Also verify low_end and reduced_motion paths
            bg.draw(surf, stage, mode=mode, low_end=True, reduced_motion=True, boost_active=False)
            bg.draw_foreground(surf, stage, mode=mode, low_end=True, reduced_motion=True, boost_active=False)

    assert len(bg._halo_cache) <= 64
    pygame.quit()


def test_background_animates_over_time_and_boost_adds_speed_lines() -> None:
    pygame.init()
    stage = STAGES[0]  # jungle
    bg = BackgroundRenderer()
    surf_a = pygame.Surface((960, 540))
    surf_b = pygame.Surface((960, 540))
    surf_boost = pygame.Surface((960, 540))

    bg.draw(surf_a, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=False)
    bg.draw_foreground(surf_a, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=False)

    bg.update(0.45, 180.0)
    bg.draw(surf_b, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=False)
    bg.draw_foreground(surf_b, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=False)

    # Frame must visibly change as winds, clouds, birds, and foliage move
    assert pygame.image.tobytes(surf_a, "RGB") != pygame.image.tobytes(surf_b, "RGB")

    bg.draw(surf_boost, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=True)
    bg.draw_foreground(surf_boost, stage, mode="modern", low_end=False, reduced_motion=False, boost_active=True)

    # Turbo boost must visibly alter the frame with stronger wind ribbons and speed lines
    assert pygame.image.tobytes(surf_b, "RGB") != pygame.image.tobytes(surf_boost, "RGB")
    pygame.quit()


def test_ambient_particles_gust_and_render_all_modes() -> None:
    pygame.init()
    pool = ParticlePool(max_particles=120)
    for ptype in ("petal", "leaf", "firefly", "snow", "dust", "ember", "spore", "ender"):
        pool.reset()
        for _ in range(10):
            pool.update(0.1, ptype, 160.0, enabled=True, low_end=False, reduced_motion=False)
        assert pool.active_count() > 0
        for mode, size in (("retro8", (320, 180)), ("classic16", (480, 270)), ("modern", (960, 540))):
            surf = pygame.Surface(size)
            pool.draw(surf, size[0] / 320.0, size[1] / 180.0, mode)
    pygame.quit()
