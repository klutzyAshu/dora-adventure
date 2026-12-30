"""Phase 8 verification: mid-run graphics mode switching, CRT overlay, and scaling."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora.game import Game
from dora.settings_manager import SettingsManager


def test_mid_run_graphics_mode_switching_and_crt(tmp_path) -> None:
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.settings_mgr = SettingsManager(tmp_path / "settings.json")
    game.start_new_run(0)
    # Skip intro card so we are in PLAYING
    game.stage_intro_timer = 0.0
    game.update(0.016)
    assert game.state == Game.STATE_PLAYING

    # Switch through every mode mid-run and render frames with CRT enabled
    for mode, expected_size in (("retro8", (320, 180)), ("classic16", (480, 270)), ("modern", (960, 540))):
        game.settings_mgr.set_working("graphics", "mode", mode)
        game.settings_mgr.set_working("graphics", "crt", True)
        game.settings_mgr.set_working("graphics", "flicker", True)
        game.settings_mgr.set_working("graphics", "pixel_perfect", True)
        game.settings_mgr.apply()
        game._apply_live_settings(resize_display=False)

        assert game.gfx.mode == mode
        assert game.gfx.get_render_surface(screen.get_size()).get_size() == expected_size
        game.update(1.0 / 60.0)
        game.render()

    # Check high-contrast + reduced motion + large text accessibility toggles render cleanly
    game.settings_mgr.set_working("accessibility", "high_contrast", True)
    game.settings_mgr.set_working("accessibility", "reduced_motion", True)
    game.settings_mgr.set_working("accessibility", "large_text", True)
    game.settings_mgr.set_working("accessibility", "visual_sound_indicators", True)
    game.settings_mgr.apply()
    game._apply_live_settings(resize_display=False)
    game.audio.play_sfx("jump", "sfx")
    game.render()
    pygame.quit()
