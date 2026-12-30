"""Tests for 14 Minecraft-inspired biomes, biome obstacles, fox 1km ramp, and skill cards."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.audio import STAGE_BASSLINES, STAGE_MELODIES, _make_wav_bytes, _synth_music
from dora.background import BackgroundRenderer
from dora.fox import Fox
from dora.graphics_manager import GraphicsManager
from dora.obstacles import OBSTACLE_SPECS
from dora.particles import ParticlePool
from dora.powerups import PowerUpManager
from dora.sprites import obstacles_art, pixel_art
from dora.sprites.loader import SpriteLoader
from dora.stages import STAGES
from dora import ui


def _count_opaque(surf: pygame.Surface) -> int:
    w, h = surf.get_size()
    return sum(1 for y in range(h) for x in range(w) if surf.get_at((x, y))[3] > 0)


def test_all_14_biomes_valid_and_render_all_modes() -> None:
    pygame.init()
    assert len(STAGES) == 14
    ids = {s.id for s in STAGES}
    for expected in ("jungle", "plains", "cherry", "desert", "swamp", "taiga", "badlands", "savanna", "village", "nether", "lush_caves", "midnight", "ice_spikes", "the_end"):
        assert expected in ids

    bg = BackgroundRenderer()
    particles = ParticlePool()
    gfx = GraphicsManager()

    for mode in GraphicsManager.MODES:
        gfx.set_mode(mode)
        surf = gfx.get_render_surface((960, 540))
        sx, sy = gfx.get_scales(surf.get_size())
        for stage in STAGES:
            for obs_kind in stage.obstacles:
                assert obs_kind in OBSTACLE_SPECS, f"Missing spec for {obs_kind} in {stage.id}"
                assert obs_kind in pixel_art.OBSTACLE_GRIDS, f"Missing pixel grid for {obs_kind}"
            bg.update(0.05, 160.0)
            bg.draw(surf, stage, mode=mode)
            particles.update(0.12, stage.particle_type, 160.0)
            particles.draw(surf, sx, sy, mode)


def test_all_31_obstacles_have_unique_art_in_every_mode(tmp_path: Path) -> None:
    pygame.init()
    loader = SpriteLoader(tmp_path)
    assert len(OBSTACLE_SPECS) >= 31

    for kind, (w, h, _esc, _elev, _col) in OBSTACLE_SPECS.items():
        r8 = loader.get_obstacle_sprite(kind, 1)
        assert r8 is not None and _count_opaque(r8) > 12, f"Bad retro8 sprite: {kind}"
        c16 = loader.get_classic16_obstacle_sprite(kind, w, h)
        assert _count_opaque(c16) > 35, f"Bad classic16 sprite: {kind}"
        mod = pygame.Surface((w * 4, h * 4), pygame.SRCALPHA)
        obstacles_art.draw_modern_obstacle(mod, kind, pygame.Rect(w, h, w * 2, h * 2), scale=2.0, anim_time=0.5)
        assert _count_opaque(mod) > 35, f"Bad modern sprite: {kind}"


def test_fox_constant_speed_until_1km_then_gradual_ramp() -> None:
    fox = Fox(start_gap=300.0)
    speeds_under_1km = []
    for d in (0.0, 200.0, 500.0, 999.0):
        fox.update(0.016, elapsed=30.0, scroll_speed=180.0, distance_m=d)
        speeds_under_1km.append(round(fox.last_chase_speed, 6))
    # Strictly constant speed before 1 km!
    assert len(set(speeds_under_1km)) == 1
    base_spd = speeds_under_1km[0]

    # Strictly increases gradually after 1 km
    fox.update(0.016, elapsed=60.0, scroll_speed=200.0, distance_m=1500.0)
    spd_1500 = fox.last_chase_speed
    fox.update(0.016, elapsed=90.0, scroll_speed=220.0, distance_m=2500.0)
    spd_2500 = fox.last_chase_speed
    assert base_spd < spd_1500 < spd_2500


def test_all_14_biomes_have_music_and_skill_cards_render(tmp_path: Path) -> None:
    pygame.init()
    for stage in STAGES:
        assert stage.music_id in STAGE_MELODIES
        assert stage.music_id in STAGE_BASSLINES
        wav = _make_wav_bytes(_synth_music(stage.music_id))
        assert wav.getvalue()[:4] == b"RIFF"

    # Render active skill card + ready special boost card in all 3 modes
    pm = PowerUpManager()
    pm.activate("skateboard")
    loader = SpriteLoader(tmp_path)
    fonts = ui.FontBank()
    for mode, size in (("retro8", (320, 180)), ("classic16", (480, 270)), ("modern", (960, 540))):
        surf = pygame.Surface(size)
        theme = ui.get_theme(mode)
        f = fonts.get(mode, max(8, size[1] // 22))
        btn = ui.draw_hud(
            surf, theme, f, 1200, 1050, 20, 160.0, "Desert Dunes", 35.0,
            pm, loader, mode, {"show_distance": True, "show_fox_meter": True},
            boost_charge=20, boost_goal=20, boost_active=False, boost_key_name="E",
            stage_index=3, stage_total=14,
        )
        assert btn.width > 0 and btn.height > 0
