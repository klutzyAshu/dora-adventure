"""Tests for 2-lane road, fox balance, coin arcs, skateboard, skins menu, and 20-coin boost."""
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from dora import settings
from dora.collectibles import CollectibleManager
from dora.fox import Fox
from dora.game import Game
from dora.obstacles import make_obstacle
from dora.powerups import PowerUpManager
from dora.settings_manager import SettingsManager


def test_two_lane_configuration() -> None:
    assert settings.NUM_LANES == 2
    assert len(settings.LANE_Y) == 2
    assert settings.LANE_Y[0] < settings.LANE_Y[1]


def test_fox_clean_runner_can_escape_long_run() -> None:
    """With zero hits over 60s at Normal difficulty, the fox must NOT catch Dora."""
    fox = Fox()
    assert fox.gap == settings.FOX_START_GAP
    dt = 0.05
    elapsed = 0.0
    for _ in range(int(60.0 / dt)):
        elapsed += dt
        fox.update(dt, elapsed=elapsed, scroll_speed=180.0, fox_speed_mult=1.0, fox_catchup_mult=1.0)
        assert not fox.catching, f"Fox unfairly caught clean runner at t={elapsed:.1f}s"
    assert fox.gap > 200.0


def test_coin_jump_arc_matches_obstacle() -> None:
    cm = CollectibleManager()
    obs = make_obstacle("cactus", lane=0, x=200.0)
    cm.spawn_jump_arc_over(obs, scroll_speed=150.0)
    assert len(cm.coins) == 5
    # Center coin should peak cleanly above the obstacle top
    mid_coin = cm.coins[2]
    assert mid_coin.y < obs.get_hitbox().top
    # Start & end coins should sit lower than the peak (true parabola)
    assert cm.coins[0].y > mid_coin.y
    assert cm.coins[-1].y > mid_coin.y


def test_skateboard_powerup_and_protection() -> None:
    pm = PowerUpManager()
    assert "skateboard" in settings.POWERUP_TYPES
    pm.activate("skateboard")
    assert pm.has_skateboard
    assert pm.speed_multiplier > 1.0
    assert pm.consume_protection() == "skateboard"
    assert not pm.has_skateboard
    assert pm.consume_protection() is None

    # Faster spawn cadence: first pickup appears within ~5-6s
    pm2 = PowerUpManager()
    pm2.update(settings.POWERUP_FIRST_SPAWN_DELAY + 0.2, 120.0, pygame.Rect(0, 0, 10, 10), safe_lane=0)
    assert len(pm2.items) == 1


def test_special_boost_charges_without_spending_coins(tmp_path: Path) -> None:
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.settings_mgr = SettingsManager(tmp_path / "settings.json")
    game.start_new_run(0)
    game.stage_intro_timer = 0.0
    game.update(0.016)

    # Not ready yet below 20 coins
    game.coins_this_run = 10
    game.boost_charge = 10
    assert game.activate_special_boost() is False

    # Ready at 20 coins; activating resets ONLY charge while coins remain 20!
    game.coins_this_run = 20
    game.boost_charge = 20
    start_gap = game.fox.gap
    assert game.activate_special_boost() is True
    assert game.coins_this_run == 20
    assert game.boost_charge == 0
    assert game.boost_timer > 0.0
    assert game.fox.gap >= start_gap

    # Verify smashing through an obstacle while boosted awards bonus score & no hit
    obs = make_obstacle("log", lane=game.player.lane, x=game.player.x)
    game.spawner.obstacles = [obs]
    game.player.lane_lerp_t = 1.0
    game.player.target_lane = obs.lane
    prev_score = game.score
    game.update(0.016)
    assert obs.hit is True
    assert game.score > prev_score
    assert game.player.state != game.player.STATE_HIT


def test_skins_menu_selection_and_render(tmp_path: Path) -> None:
    pygame.init()
    screen = pygame.display.set_mode((960, 540))
    game = Game(screen)
    game.settings_mgr = SettingsManager(tmp_path / "settings.json")
    game.state = Game.STATE_SKINS
    game.render()
    assert len(game._skin_btn_rects) == 4

    # Cycle from Native Dora to first Minecraft skin (dora_mc)
    game._adjust_skins_row(0, 1)
    assert game.settings_mgr.saved["graphics"]["player_model"] == "minecraft"
    assert game.settings_mgr.saved["graphics"]["mc_skin"] == "dora_mc"
    game.render()

    # Toggle overlay and cycle arm model
    game._adjust_skins_row(1, 1)
    assert game.settings_mgr.saved["graphics"]["mc_overlay"] is False
    game._adjust_skins_row(2, 1)
    assert game.settings_mgr.saved["graphics"]["mc_arm_model"] == "classic"
    game.render()
    pygame.quit()
