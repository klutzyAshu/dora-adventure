"""Comprehensive tests for Main Menu bug fixes, zero black gaps, layout bounds, and submenu polish."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.game import Game
from dora.save_system import SaveSystem
from dora.settings_manager import SettingsManager
from dora.stages import STAGES


def _make_game(tmp_path: Path, size=(960, 540)) -> Game:
    pygame.init()
    screen = pygame.display.set_mode(size)
    game = Game(screen)
    game.settings_mgr = SettingsManager(tmp_path / "settings.json")
    game.save_sys = SaveSystem(tmp_path / "save.json")
    game._apply_live_settings(resize_display=False)
    return game


def test_menu_no_black_gaps_across_modes_and_resolutions(tmp_path: Path) -> None:
    resolutions = [(640, 360), (800, 600), (960, 540), (1024, 768), (1280, 720), (1366, 768), (1920, 1080)]
    for mode in ("retro8", "classic16", "modern"):
        for res in resolutions:
            game = _make_game(tmp_path, res)
            game.settings_mgr.saved["graphics"]["mode"] = mode
            game.gfx.set_mode(mode)
            game.state = Game.STATE_MENU
            game.menu_anim_time = 1.0
            game.render()
            w, h = res
            # Check all 4 screen borders: NO black pillarbox/letterbox gap allowed
            for x, y in ((0, h // 4), (w - 1, h // 4), (w - 2, h // 2), (w // 2, 0), (w // 2, h - 1)):
                px = game.screen.get_at((x, y))[:3]
                assert px != (0, 0, 0) and px != settings.COLOR_BLACK, (
                    f"Black border gap at ({x},{y}) in mode={mode} res={res}: {px}"
                )
            # All 6 menu buttons must stay cleanly inside render bounds without overlapping
            rw, rh = game.gfx.get_render_surface(res).get_size()
            assert len(game._btn_rects) == 6
            for i, r in enumerate(game._btn_rects):
                assert r.left >= 0 and r.top >= 0 and r.right <= rw and r.bottom <= rh, (
                    f"Button {i} clipped in {mode} {res}: {r} vs ({rw},{rh})"
                )
                if i > 0:
                    assert r.top >= game._btn_rects[i - 1].bottom, (
                        f"Button {i} overlaps previous in {mode} {res}"
                    )
    pygame.quit()


def test_menu_keyboard_and_mouse_navigation(tmp_path: Path) -> None:
    game = _make_game(tmp_path, (960, 540))
    game.state = Game.STATE_MENU
    game.menu_anim_time = 1.0
    game.render()
    assert game.menu_idx == 0

    # W/S & Up/Down wrap cleanly
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
    assert game.menu_idx == 1
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    assert game.menu_idx == 2
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
    assert game.menu_idx == 1
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_w))
    assert game.menu_idx == 0

    # Mouse hover updates selection; click opens Skins (convert render coords -> window coords)
    rw, rh = game.gfx.get_render_surface((960, 540)).get_size()
    skins_rect = game._btn_rects[1]
    win_pos = (int(skins_rect.centerx * 960 / rw), int(skins_rect.centery * 540 / rh))
    game.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=win_pos))
    assert game.menu_idx == 1
    game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=win_pos))
    assert game.state == Game.STATE_SKINS

    # ESC returns to main menu
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert game.state == Game.STATE_MENU
    pygame.quit()


def test_stage_select_keeps_locked_stages_locked_and_renders_all_submenus(tmp_path: Path) -> None:
    game = _make_game(tmp_path, (960, 540))
    # Only stage 0 unlocked initially
    assert game.save_sys.unlocked_stages == [0]

    game.state = Game.STATE_STAGE_SELECT
    game.render()
    assert len(game._btn_rects) >= 1

    # Trying to launch locked stage 5 must NOT unlock it or start a run
    game.stage_sel_idx = 5
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert game.state == Game.STATE_STAGE_SELECT
    assert 5 not in game.save_sys.unlocked_stages
    assert "unlock" in game.status_banner.lower()

    # Render every submenu across all 3 modes including large_text=True
    for mode in ("retro8", "classic16", "modern"):
        game.settings_mgr.saved["graphics"]["mode"] = mode
        game.settings_mgr.saved["accessibility"]["large_text"] = (mode == "modern")
        game.gfx.set_mode(mode)
        for st in (Game.STATE_MENU, Game.STATE_SKINS, Game.STATE_STAGE_SELECT, Game.STATE_HOW_TO, Game.STATE_SETTINGS, Game.STATE_PAUSED, Game.STATE_GAME_OVER):
            game.state = st
            game.update(0.05)
            game.render()

    # Verify VIDEORESIZE safely resizes display without crashing
    game.handle_event(pygame.event.Event(pygame.VIDEORESIZE, w=1100, h=620))
    assert game.display_mgr.current_size == (1100, 620)
    game.state = Game.STATE_MENU
    game.render()
    assert len(STAGES) == 14
    pygame.quit()
