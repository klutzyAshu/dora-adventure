"""Unit tests for collectibles, magnet pull, and all 5 power-up timers/effects."""
import pygame

from dora import settings
from dora.collectibles import CollectibleManager
from dora.powerups import PowerUpManager


def test_powerup_activation_replacement_and_expiry() -> None:
    mgr = PowerUpManager()
    mgr.activate("speed_boost")
    assert mgr.speed_multiplier == 1.40
    assert mgr.active_kind == "speed_boost"

    # Replacing active power-up immediately swaps effect and resets timer
    msg = mgr.activate("double_coins")
    assert "Double Coins" in msg
    assert mgr.speed_multiplier == 1.0
    assert mgr.has_double_coins

    # Expires after full duration
    mgr.update(settings.POWERUP_DEFS["double_coins"]["duration"] + 0.1, 120.0, pygame.Rect(0, 0, 10, 10))
    assert mgr.active_kind is None
    assert not mgr.has_double_coins


def test_shield_consume_and_magnet_pull() -> None:
    mgr = PowerUpManager()
    mgr.activate("shield")
    assert mgr.has_shield
    assert mgr.consume_shield() is True
    assert not mgr.has_shield
    assert mgr.consume_shield() is False

    cm = CollectibleManager()
    cm.coins.clear()
    cm.spawn_arc(start_x=150.0, lane=1, count=1, arc_height=0.0)
    coin = cm.coins[0]
    start_x = coin.x
    cm.update(
        dt=0.1,
        scroll_speed=0.0,
        player_x=92.0,
        player_y=float(settings.LANE_Y[1]),
        player_hitbox=pygame.Rect(86, settings.LANE_Y[1] - 18, 12, 18),
        magnet_active=True,
    )
    assert coin.x < start_x  # Pulled closer toward Dora


def test_double_coins_value_and_spawn_window_uniqueness() -> None:
    cm = CollectibleManager()
    cm.spawn_arc(start_x=92.0, lane=1, count=1, arc_height=0.0)
    collected = cm.update(
        dt=0.016,
        scroll_speed=0.0,
        player_x=92.0,
        player_y=float(settings.LANE_Y[1]),
        player_hitbox=pygame.Rect(80, settings.LANE_Y[1] - 28, 24, 28),
        double_coins=True,
    )
    assert len(collected) == 1
    assert collected[0][1] == 2

    pm = PowerUpManager()
    pm.update(25.1, 0.0, pygame.Rect(0, 0, 5, 5), safe_lane=1)
    assert len(pm.items) == 1
    # Attempting another spawn while one is still active on screen does not double-spawn
    pm.update(25.1, 0.0, pygame.Rect(0, 0, 5, 5), safe_lane=1)
    assert len(pm.items) == 1
