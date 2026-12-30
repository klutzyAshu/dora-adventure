"""Verify all 6 stages render cleanly across all 3 graphics modes."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora.background import BackgroundRenderer
from dora.graphics_manager import GraphicsManager
from dora.particles import ParticlePool
from dora.stages import STAGES


def test_all_stages_all_graphics_modes_render() -> None:
    pygame.init()
    bg = BackgroundRenderer()
    particles = ParticlePool()
    gfx = GraphicsManager()

    for mode in GraphicsManager.MODES:
        gfx.set_mode(mode)
        surf = gfx.get_render_surface((960, 540))
        sx, sy = gfx.get_scales(surf.get_size())
        for stage in STAGES:
            bg.update(0.1, 140.0)
            bg.draw(surf, stage, mode=mode)
            particles.update(0.2, stage.particle_type, 140.0)
            particles.draw(surf, sx, sy, mode)
    # Distinct colors check across stages
    sky_colors = {s.sky_top for s in STAGES}
    assert len(sky_colors) == len(STAGES)
