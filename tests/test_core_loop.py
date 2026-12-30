"""Phase 1 core loop tests: lane switching, jump, slide, and collision."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.keybinding_manager import KeybindingManager
from dora.player import Player


def _tap(mgr: KeybindingManager, action: str) -> None:
    key = mgr.get_key(action)
    mgr.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def _release(mgr: KeybindingManager, action: str) -> None:
    key = mgr.get_key(action)
    mgr.handle_event(pygame.event.Event(pygame.KEYUP, key=key))


def test_player_lane_switch_interpolation() -> None:
    mgr = KeybindingManager()
    player = Player()
    assert player.lane == 1

    _tap(mgr, "left")
    player.update(0.06, mgr)
    mgr.begin_frame()
    _release(mgr, "left")
    assert settings.LANE_Y[0] < player.y_base < settings.LANE_Y[1]

    player.update(0.10, mgr)
    assert player.lane == 0
    assert player.y_base == settings.LANE_Y[0]

    _tap(mgr, "right")
    player.update(0.20, mgr)
    mgr.begin_frame()
    assert player.lane == 1
    assert player.y_base == settings.LANE_Y[1]


def test_player_jump_peak_and_airtime() -> None:
    mgr = KeybindingManager()
    player = Player()
    _tap(mgr, "jump")
    peak = 0.0
    dt = 1.0 / 60.0
    for _ in range(45):
        player.update(dt, mgr)
        mgr.begin_frame()
        _release(mgr, "jump")
        peak = max(peak, player.z_height)
    assert 52.0 <= peak <= 56.5
    assert player.is_grounded


def test_player_slide_reduces_hitbox() -> None:
    mgr = KeybindingManager()
    player = Player()
    normal_h = player.get_hitbox().height
    _tap(mgr, "slide")
    player.update(0.05, mgr)
    mgr.begin_frame()
    assert player.is_sliding
    assert player.get_hitbox().height <= normal_h * 0.55

    for _ in range(35):
        player.update(1.0 / 60.0, mgr)
    assert not player.is_sliding
    assert player.get_hitbox().height == normal_h
