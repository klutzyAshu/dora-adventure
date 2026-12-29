"""Obstacle entities and basic fair spawner (expanded per stage in Phase 3)."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List

import pygame

import settings


@dataclass
class Obstacle:
    """Single obstacle placed on one lane."""

    kind: str
    lane: int
    x: float
    width: int
    height: int
    escape: str  # "jump", "slide", or "lane"
    elevated: bool = False  # True for overhead hazards (slide under)
    hit: bool = False
    color: tuple[int, int, int] = settings.COLOR_OBS_DEFAULT

    def get_hitbox(self) -> pygame.Rect:
        base_y = settings.LANE_Y[self.lane]
        if self.elevated:
            # Hangs above ground so sliding Dora passes safely underneath
            bottom = base_y - 10
            top = bottom - self.height
        else:
            bottom = base_y
            top = bottom - self.height
        return pygame.Rect(int(self.x), int(top), int(self.width), int(self.height))


class ObstacleSpawner:
    """Simple lane-fair spawner for Phase 1 core loop."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.obstacles: List[Obstacle] = []
        self.distance_since_spawn: float = 0.0
        self.next_spawn_gap: float = 180.0

    def reset(self) -> None:
        self.obstacles.clear()
        self.distance_since_spawn = 0.0
        self.next_spawn_gap = 180.0

    def update(self, dt: float, scroll_speed: float, gap_multiplier: float = 1.0) -> None:
        move = scroll_speed * dt
        for obs in self.obstacles:
            obs.x -= move
        self.obstacles = [o for o in self.obstacles if o.x + o.width > -40]

        self.distance_since_spawn += move
        if self.distance_since_spawn >= self.next_spawn_gap:
            self.distance_since_spawn = 0.0
            self._spawn_basic_pattern()
            self.next_spawn_gap = settings.MIN_SAME_LANE_GAP * gap_multiplier * self.rng.uniform(0.85, 1.25)

    def _spawn_basic_pattern(self) -> None:
        # Guarantee at least one open lane every spawn
        safe_lane = self.rng.randrange(settings.NUM_LANES)
        lanes = [i for i in range(settings.NUM_LANES) if i != safe_lane]
        chosen = self.rng.sample(lanes, k=self.rng.choice([1, 2]))
        spawn_x = float(settings.INTERNAL_WIDTH + 24)
        for lane in chosen:
            choice = self.rng.choice(["log", "branch", "rock"])
            if choice == "branch":
                self.obstacles.append(
                    Obstacle(kind="branch", lane=lane, x=spawn_x, width=22, height=18, escape="slide", elevated=True)
                )
            elif choice == "log":
                self.obstacles.append(
                    Obstacle(kind="log", lane=lane, x=spawn_x, width=18, height=14, escape="jump")
                )
            else:
                self.obstacles.append(
                    Obstacle(kind="rock", lane=lane, x=spawn_x, width=16, height=16, escape="jump")
                )
