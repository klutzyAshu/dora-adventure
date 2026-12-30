"""Tests for the Minecraft skin system and refined Dora/Fox character models."""
import os
import struct
import zlib
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora.game import Game
from dora.settings_manager import SettingsManager
from dora.sprites import procedural
from dora.sprites.loader import SpriteLoader
from dora.sprites.minecraft_skin import (
    BUILTIN_SKIN_IDS,
    MinecraftSkinManager,
    build_builtin_skin,
    detect_arm_model,
    extract_skin_parts,
    is_valid_skin_surface,
    render_minecraft_player_surface,
)

PLAYER_STATES = ("RUN", "JUMP", "SLIDE", "FALL", "HIT", "LAND")
FOX_STATES = ("run", "snarl", "lunge", "hop")


def _count_opaque(surf: pygame.Surface) -> int:
    w, h = surf.get_size()
    return sum(1 for y in range(h) for x in range(w) if surf.get_at((x, y))[3] > 0)


def test_builtin_minecraft_skins_and_arm_detection() -> None:
    pygame.init()
    for skin_id in BUILTIN_SKIN_IDS:
        surf = build_builtin_skin(skin_id)
        assert is_valid_skin_surface(surf)
        assert surf.get_size() == (64, 64)
        assert _count_opaque(surf) > 500

    assert detect_arm_model(build_builtin_skin("alex")) == "slim"
    assert detect_arm_model(build_builtin_skin("steve")) == "classic"
    assert detect_arm_model(build_builtin_skin("dora_mc")) == "classic"
    assert detect_arm_model(build_builtin_skin("fox_hoodie")) == "classic"


def test_legacy_64x32_skin_mirrors_limbs() -> None:
    pygame.init()
    legacy = pygame.Surface((64, 32), pygame.SRCALPHA)
    # Paint distinctive head, body, right arm, right leg on legacy sheet
    pygame.draw.rect(legacy, (240, 190, 150, 255), (0, 8, 32, 8))
    pygame.draw.rect(legacy, (60, 120, 220, 255), (16, 20, 24, 12))
    pygame.draw.rect(legacy, (220, 60, 60, 255), (40, 20, 16, 12))
    pygame.draw.rect(legacy, (40, 180, 80, 255), (0, 20, 16, 12))

    assert is_valid_skin_surface(legacy)
    parts = extract_skin_parts(legacy, skin_id="legacy_test", arm_model="auto")
    assert parts.is_legacy is True
    assert parts.arm_model == "classic"
    assert parts.head_hat_side is None
    assert parts.l_arm_ov_side is None
    assert _count_opaque(parts.l_arm_side) > 0
    assert _count_opaque(parts.l_leg_side) > 0


def _save_png(surf: pygame.Surface, path: Path) -> None:
    """Save RGBA surface as a PNG, falling back to stdlib when SDL_image is absent."""
    if pygame.image.get_extended():
        pygame.image.save(surf, str(path))
        return
    w, h = surf.get_size()
    rgba = pygame.image.tobytes(surf, "RGBA")
    raw = b"".join(b"\x00" + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))

    def chunk(ctype: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def test_minecraft_custom_png_discovery_and_corrupt_fallback(tmp_path: Path) -> None:
    pygame.init()
    skins_dir = tmp_path / "skins"
    skins_dir.mkdir(parents=True)

    # Save valid custom 64x64 PNG
    custom = build_builtin_skin("steve")
    _save_png(custom, skins_dir / "hero.png")
    # Save invalid dimension PNG and corrupt file
    bad_size = pygame.Surface((32, 32), pygame.SRCALPHA)
    bad_size.fill((255, 0, 0, 255))
    _save_png(bad_size, skins_dir / "wrong_size.png")
    (skins_dir / "corrupt.png").write_bytes(b"not a png file")

    mgr = MinecraftSkinManager(skins_dir)
    ids = mgr.list_skin_ids()
    assert "hero" in ids
    assert "wrong_size" in ids
    assert "corrupt" in ids

    assert mgr.get_raw_skin("hero").get_size() == (64, 64)
    # Invalid / corrupt skins must safely fall back to built-in 64x64 skin
    assert is_valid_skin_surface(mgr.get_raw_skin("wrong_size"))
    assert is_valid_skin_surface(mgr.get_raw_skin("corrupt"))
    assert is_valid_skin_surface(mgr.get_raw_skin("does_not_exist"))


def test_minecraft_render_all_states_and_options() -> None:
    pygame.init()
    parts = extract_skin_parts(build_builtin_skin("dora_mc"), skin_id="dora_mc")
    for state in PLAYER_STATES:
        for overlay in (True, False):
            for flash in (False, True):
                spr = render_minecraft_player_surface(
                    parts, state, frame_idx=0, scale=1.5,
                    show_overlay=overlay, hit_flash=flash,
                )
                assert _count_opaque(spr) > 40


def test_refined_dora_and_fox_distinct_across_modes(tmp_path: Path) -> None:
    pygame.init()
    loader = SpriteLoader(tmp_path)

    for state in PLAYER_STATES:
        r8 = loader.get_dora_frame(state, 0, scale=1)
        c16 = loader.get_classic16_dora_frame(state, 0, hit_flash=False)
        assert _count_opaque(r8) > 30
        assert _count_opaque(c16) > 80
        # classic16 uses genuinely higher-resolution sprites than retro8
        assert c16.get_width() > r8.get_width()
        assert c16.get_height() > r8.get_height()

        mod_surf = pygame.Surface((80, 80), pygame.SRCALPHA)
        procedural.draw_modern_dora(mod_surf, 40.0, 72.0, state, 0, scale=2.2)
        assert _count_opaque(mod_surf) > 150

    for state in FOX_STATES:
        r8 = loader.get_fox_frame(state, 0, scale=1)
        c16 = loader.get_classic16_fox_frame(state, 0)
        assert _count_opaque(r8) > 30
        assert _count_opaque(c16) > 80
        assert c16.get_width() > r8.get_width()
        assert c16.get_height() > r8.get_height()

        mod_surf = pygame.Surface((120, 80), pygame.SRCALPHA)
        procedural.draw_modern_fox(mod_surf, 60.0, 68.0, state, 0, scale=2.0)
        assert _count_opaque(mod_surf) > 150


def test_settings_persistence_and_live_minecraft_render(tmp_path: Path) -> None:
    pygame.init()
    cfg_path = tmp_path / "settings.json"
    sm = SettingsManager(cfg_path)
    sm.set_working("graphics", "player_model", "minecraft")
    sm.set_working("graphics", "mc_skin", "alex")
    sm.set_working("graphics", "mc_overlay", False)
    sm.set_working("graphics", "mc_arm_model", "slim")
    sm.apply()

    reloaded = SettingsManager(cfg_path)
    assert reloaded.saved["graphics"]["player_model"] == "minecraft"
    assert reloaded.saved["graphics"]["mc_skin"] == "alex"
    assert reloaded.saved["graphics"]["mc_overlay"] is False
    assert reloaded.saved["graphics"]["mc_arm_model"] == "slim"

    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.settings_mgr = reloaded
    game._apply_live_settings(resize_display=False)

    # Render menu & gameplay in all 3 graphics modes with Minecraft skin enabled
    for mode in ("retro8", "classic16", "modern"):
        game.gfx.set_mode(mode)
        game.state = Game.STATE_MENU
        game.render()
        game.start_new_run(0)
        game.stage_intro_timer = 0.0
        game.update(0.016)
        game.render()
    pygame.quit()
