"""Tests for keybinding layouts, rebinding, conflict detection, swap, and persistence."""
from pathlib import Path

import pygame

from dora.keybinding_manager import KeybindingManager
from dora.player import Player
from dora.settings_manager import SettingsManager


def test_layouts_and_simultaneous_presses() -> None:
    kb = KeybindingManager()
    assert kb.get_key("jump") == pygame.K_w
    assert kb.set_layout("arrows") is True
    assert kb.get_key("jump") == pygame.K_UP
    assert kb.get_key("left") == pygame.K_LEFT

    # Simultaneous Left + Jump
    kb.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
    kb.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
    assert kb.is_pressed("left") and kb.is_pressed("jump")
    assert kb.is_just_pressed("left") and kb.is_just_pressed("jump")

    player = Player()
    player.update(0.05, kb)
    assert player.target_lane == 0
    assert player.z_height > 0.0


def test_rebinding_cancel_conflict_and_swap() -> None:
    kb = KeybindingManager()
    # Listening mode cancelled by ESC
    kb.start_listening("jump")
    assert kb.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)) == "cancelled"
    assert kb.get_key("jump") == pygame.K_w

    # Conflict detection prevents silent overwrite
    kb.start_listening("jump")
    assert kb.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)) == "conflict"
    assert kb.get_key("jump") == pygame.K_w
    assert kb.get_key("slide") == pygame.K_s
    assert kb.pending_conflict is not None

    # Explicit swap exchanges keys cleanly
    ok, _msg = kb.confirm_swap()
    assert ok is True
    assert kb.get_key("jump") == pygame.K_s
    assert kb.get_key("slide") == pygame.K_w

    # Pause cannot bind to an already-used key
    ok_p, msg_p = kb.attempt_bind("pause", pygame.K_a)
    assert ok_p is False
    assert "Pause" in msg_p
    assert kb.get_key("pause") == pygame.K_ESCAPE


def test_custom_bindings_persist_across_restart(tmp_path: Path) -> None:
    cfg_path = tmp_path / "settings.json"
    sm1 = SettingsManager(cfg_path)
    ok, _ = sm1.working_keybindings.attempt_bind("jump", pygame.K_SPACE)
    assert ok is True
    assert sm1.is_dirty() is True
    sm1.apply()
    assert sm1.is_dirty() is False

    # Simulate restart by loading from disk into a fresh manager
    sm2 = SettingsManager(cfg_path)
    assert sm2.saved_keybindings.get_key("jump") == pygame.K_SPACE

    # Restore defaults resets bindings only
    sm2.working_keybindings.restore_defaults()
    sm2.apply()
    assert sm2.saved_keybindings.get_key("jump") == pygame.K_w


def test_player_has_no_hardcoded_keys() -> None:
    src = Path(__file__).resolve().parent.parent.joinpath("dora", "player.py").read_text(encoding="utf-8")
    assert "pygame.K_" not in src
    assert "key.get_pressed" not in src
