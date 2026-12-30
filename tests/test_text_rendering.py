"""Tests ensuring clean transparent text (no black shadows/boxes) and zero text errors."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import menus, ui
from dora.game import Game
from dora.powerups import PowerUpManager
from dora.sprites.loader import SpriteLoader
from dora.stages import STAGES


def test_safefont_clean_alpha_empty_strings_and_bitmap_glyphs() -> None:
    pygame.init()
    for pixel in (False, True):
        font = ui.SafeFont(18, pixel=pixel)
        for text in ("", None, "SCORE 120", "CHARACTER & SKINS", "64x64 | Classic", "SETTINGS *Unsaved*"):
            for aa in (False, True):
                s = font.render(text, aa, (248, 250, 252))
                assert s.get_width() >= 1 and s.get_height() >= 1
                assert s.get_bitsize() == 32
                assert s.get_flags() & pygame.SRCALPHA
                assert s.get_colorkey() is None
        faded = font.render_alpha("Biome 1/14: Green Jungle", True, (168, 226, 92), 128)
        assert faded.get_bitsize() == 32
        assert faded.get_flags() & pygame.SRCALPHA
    # Ensure previously missing retro8 symbols exist in _BITMAP_GLYPHS
    for ch in ("&", "|", "*", ";", '"', "#", "$", "@", "~", "\\", "^"):
        assert ch in ui._BITMAP_GLYPHS, f"Missing bitmap glyph for {ch!r}"
    pygame.quit()


def test_hud_text_has_no_black_shadow_underneath() -> None:
    pygame.init()
    fb = ui.FontBank()
    pm = PowerUpManager()
    pm.activate("fox_repellent")
    loader = SpriteLoader()
    for mode, size in (("retro8", (320, 180)), ("classic16", (480, 270)), ("modern", (960, 540)), ("modern", (1920, 1080))):
        surf = pygame.Surface(size)
        surf.fill((120, 190, 240))
        theme = ui.get_theme(mode)
        sf = (size[0] / 320.0 + size[1] / 180.0) * 0.5
        f = fb.get(mode, max(8, int(9 * sf)))
        ui.draw_hud(
            surf, theme, f, 1234, 567, 89, 112.0, "Green Jungle", 25.0,
            pm, loader, mode, {"show_distance": True, "show_fox_meter": True},
        )
        # Top-left HUD text area must contain ZERO black shadow pixels!
        tw, th = size[0] // 4, size[1] // 4
        dark = sum(
            1 for y in range(0, th, 2) for x in range(0, tw, 2)
            if surf.get_at((x, y))[0] < 30 and surf.get_at((x, y))[1] < 30 and surf.get_at((x, y))[2] < 30
        )
        assert dark == 0, f"Found {dark} dark shadow/box pixels behind top-left HUD text in {mode} {size}"
    pygame.quit()


def test_stage_intro_floating_text_has_no_black_box() -> None:
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.stage_intro_timer = 1.5
    game.stage_intro_duration = 2.5
    surf = pygame.Surface((960, 540))
    surf.fill((120, 190, 240))
    f_md = game.fonts.get("modern", 36)
    menus.draw_stage_intro(game, surf, STAGES[2], f_md, 3.0, 3.0)
    # Center band background around text must NOT be a dark rectangle!
    dark = sum(
        1 for y in range(int(540 * 0.14), int(540 * 0.28), 3)
        for x in range(200, 760, 3)
        if surf.get_at((x, y))[0] < 40 and surf.get_at((x, y))[1] < 40 and surf.get_at((x, y))[2] < 40
    )
    assert dark == 0, f"Found dark background box ({dark} px) behind floating biome intro text"
    pygame.quit()
