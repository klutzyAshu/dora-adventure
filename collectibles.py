"""Coins: arc spawning above safe lanes, magnet pull, animation, and collection."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame

import settings


@dataclass
class Coin:
    x: float
    y: float
    lane: int
    value: int = 1
    collected: bool = False
    bob_phase: float = 0.0
    magnetized: bool = False

    def get_hitbox(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 5), int(self.y - 5), 10, 10)


class CollectibleManager:
    """Manages coin spawning, movement, magnet attraction, and rendering."""

    MAGNET_RADIUS = 120.0

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.coins: List[Coin] = []
        self.anim_time: float = 0.0
        self.distance_since_arc: float = 0.0
        self.next_arc_gap: float = 95.0

    def reset(self) -> None:
        self.coins.clear()
        self.anim_time = 0.0
        self.distance_since_arc = 0.0
        self.next_arc_gap = 95.0

    def spawn_arc(self, start_x: float, lane: int, count: int = 5, arc_height: float = 20.0) -> None:
        """Spawn a neat arc of coins above a safe lane."""
        base_y = settings.LANE_Y[lane] - 12.0
        spacing = 15.0
        for i in range(count):
            t = i / max(1, count - 1)
            lift = 4.0 * arc_height * t * (1.0 - t)
            self.coins.append(
                Coin(
                    x=start_x + i * spacing,
                    y=base_y - lift,
                    lane=lane,
                    bob_phase=i * 0.45,
                )
            )

    def update(
        self,
        dt: float,
        scroll_speed: float,
        player_x: float,
        player_y: float,
        player_hitbox: pygame.Rect,
        magnet_active: bool = False,
        double_coins: bool = False,
        safe_lane: int = 1,
        obstacles: list | None = None,
    ) -> List[Tuple[Coin, int]]:
        """Move coins, pull toward Dora if magnet active, and return collected (coin, value) pairs."""
        self.anim_time += dt
        move = scroll_speed * dt
        self.distance_since_arc += move
        if self.distance_since_arc >= self.next_arc_gap:
            self.distance_since_arc = 0.0
            spawn_x = float(settings.INTERNAL_WIDTH + 34)
            # Ensure arc doesn't overlap any obstacle in chosen lane
            lane = safe_lane
            if obstacles:
                for cand in (safe_lane, 0, 1, 2):
                    blocked = any(
                        o.lane == cand and o.x > spawn_x - 20 and o.x < spawn_x + 90
                        for o in obstacles
                    )
                    if not blocked:
                        lane = cand
                        break
            self.spawn_arc(spawn_x, lane, count=self.rng.randint(3, 6), arc_height=self.rng.choice([8.0, 22.0, 32.0]))
            self.next_arc_gap = self.rng.uniform(115.0, 195.0)

        collected: List[Tuple[Coin, int]] = []
        p_cx = player_x
        p_cy = player_y - 11.0
        collect_rect = player_hitbox.inflate(6, 6)

        for coin in self.coins:
            coin.x -= move
            if magnet_active:
                dx = p_cx - coin.x
                dy = p_cy - coin.y
                dist = math.hypot(dx, dy)
                if 1.0 < dist <= self.MAGNET_RADIUS:
                    coin.magnetized = True
                    pull = 240.0 * dt
                    coin.x += (dx / dist) * pull
                    coin.y += (dy / dist) * pull
            if not coin.collected and collect_rect.colliderect(coin.get_hitbox()):
                coin.collected = True
                val = coin.value * (2 if double_coins else 1)
                collected.append((coin, val))

        self.coins = [c for c in self.coins if not c.collected and c.x > -24]
        return collected

    def draw(
        self,
        surf: pygame.Surface,
        scale_x: float,
        scale_y: float,
        mode: str,
        loader=None,
    ) -> None:
        s = (scale_x + scale_y) * 0.5
        override = loader.load_image("collectibles/coin.png") if loader else None
        for coin in self.coins:
            bob = math.sin(self.anim_time * 6.0 + coin.bob_phase) * 1.8
            cx = int(coin.x * scale_x)
            cy = int((coin.y + bob) * scale_y)
            if override is not None:
                sz = max(6, int(10 * s))
                surf.blit(pygame.transform.scale(override, (sz, sz)), (cx - sz // 2, cy - sz // 2))
                continue
            spin = abs(math.cos(self.anim_time * 5.0 + coin.bob_phase))
            rx = max(2, int((1.5 + 3.2 * spin) * scale_x))
            ry = max(3, int(4.6 * scale_y))
            if mode == "modern":
                pygame.draw.ellipse(surf, (196, 132, 18), (cx - rx - 1, cy - ry - 1, rx * 2 + 2, ry * 2 + 2))
                pygame.draw.ellipse(surf, (252, 212, 58), (cx - rx, cy - ry, rx * 2, ry * 2))
                if rx >= 3:
                    pygame.draw.ellipse(surf, (255, 246, 178), (cx - rx // 2, cy - ry // 2, max(2, rx // 2), max(2, ry // 2)))
            else:
                pygame.draw.ellipse(surf, (148, 92, 16), (cx - rx - 1, cy - ry - 1, rx * 2 + 2, ry * 2 + 2))
                pygame.draw.ellipse(surf, (250, 214, 52), (cx - rx, cy - ry, rx * 2, ry * 2))
                pygame.draw.rect(surf, (255, 250, 198), (cx, cy - ry // 2, max(1, int(scale_x)), max(1, int(scale_y * 2))))
