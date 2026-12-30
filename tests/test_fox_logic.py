"""Unit tests for Fox gap, danger meter, reactions, repellent, and catch logic."""
from dora import settings
from dora.fox import Fox


def test_fox_danger_bounds() -> None:
    fox = Fox(start_gap=400.0)
    assert fox.danger == 0.0
    fox.gap = 200.0
    assert fox.danger == 50.0
    fox.gap = 0.0
    assert fox.danger == 100.0
    fox.gap = -50.0
    assert fox.danger == 100.0
    fox.gap = 500.0
    assert fox.danger == 0.0


def test_fox_hit_penalty_and_shield() -> None:
    fox = Fox(start_gap=200.0)
    assert fox.on_player_hit(shielded=True) is False
    assert fox.gap == 200.0

    assert fox.on_player_hit(shielded=False) is True
    assert fox.gap == 200.0 - settings.FOX_HIT_PENALTY


def test_fox_clean_run_recovery() -> None:
    fox = Fox(start_gap=200.0)
    # Survive slightly over 5 seconds at zero ramp simulation check
    fox.base_chase_speed = 0.0
    fox.update(5.05, elapsed=0.0, scroll_speed=120.0, fox_speed_mult=0.0)
    assert fox.gap == 230.0


def test_fox_snarl_and_repellent() -> None:
    fox = Fox(start_gap=55.0)
    fox.update(0.016, elapsed=0.0, scroll_speed=120.0)
    assert fox.is_snarling
    assert fox.state == Fox.STATE_SNARL

    prev = fox.gap
    fox.apply_repellent(push_back=150.0, duration=5.0)
    assert abs(fox.gap - (prev + 150.0)) < 1e-6
    assert fox.on_player_hit(shielded=False) is False
    assert abs(fox.gap - (prev + 150.0)) < 1e-6

    prev_gap = fox.gap
    fox.update(1.0, elapsed=30.0, scroll_speed=200.0)
    assert fox.gap == prev_gap  # Blocked during repellent duration


def test_fox_coin_hop_and_catch_sequence() -> None:
    fox = Fox(start_gap=180.0)
    fox.on_coin_collected()
    fox.update(0.05, elapsed=0.0, scroll_speed=120.0)
    assert fox.state == Fox.STATE_HOP
    assert fox.get_hop_offset() > 0.0

    fox.gap = 50.0
    fox.on_player_hit(shielded=False)
    assert fox.catching is True
    assert fox.state == Fox.STATE_LUNGE
    assert fox.catch_complete is False

    fox.update(settings.FOX_CATCH_ANIM_TIME + 0.1, elapsed=10.0, scroll_speed=150.0)
    assert fox.catch_complete is True
