"""Coins: jump-matched arc/line spawning, lane shadows, magnet pull, and rendering."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame

from dora import settings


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
    """Manages context-aware coin spawning, magnet pull, and lane-aligned rendering."""

    MAGNET_RADIUS = 125.0

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.coins: List[Coin] = []
        self.anim_time: float = 0.0
        self.distance_since_arc: float = 0.0
        self.next_arc_gap: float = 70.0
        self._glow_cache: dict[int, pygame.Surface] = {}

    def reset(self) -> None:
        self.coins.clear()
        self.anim_time = 0.0
        self.distance_since_arc = 0.0
        self.next_arc_gap = 70.0

    def spawn_arc(
        self,
        start_x: float,
        lane: int,
        count: int = 5,
        arc_height: float = 0.0,
        spacing: float = 15.0,
        base_offset: float = 12.0,
    ) -> None:
        """Spawn a flat coin line or a jump-matched parabola along `lane`."""
        lane = max(0, min(settings.NUM_LANES - 1, lane))
        base_y = settings.LANE_Y[lane] - base_offset
        for i in range(count):
            t = i / max(1, count - 1)
            lift = 4.0 * arc_height * t * (1.0 - t)
            self.coins.append(
                Coin(
                    x=start_x + i * spacing,
                    y=base_y - lift,
                    lane=lane,
                    bob_phase=i * 0.40,
                )
            )

    def spawn_jump_arc_over(self, obs, scroll_speed: float) -> None:
        """Place coins along Dora's actual jump trajectory directly over `obs`."""
        span = max(56.0, min(88.0, scroll_speed * settings.JUMP_AIRTIME * 0.72))
        count = 5
        obs_cx = obs.x + obs.width * 0.5
        start_x = obs_cx - span * 0.5
        spacing = span / (count - 1)
        # Match jump apex comfortably above obstacle top without floating weirdly high
        arc_h = min(40.0, max(24.0, settings.JUMP_PEAK_HEIGHT * 0.68))
        self.spawn_arc(start_x, obs.lane, count=count, arc_height=arc_h, spacing=spacing, base_offset=12.0)

    def update(
        self,
        dt: float,
        scroll_speed: float,
        player_x: float,
        player_y: float,
        player_hitbox: pygame.Rect,
        magnet_active: bool = False,
        double_coins: bool = False,
        safe_lane: int = 0,
        obstacles: list | None = None,
    ) -> List[Tuple[Coin, int]]:
        """Move coins, pull toward Dora if magnet active, and return collected (coin, value) pairs."""
        self.anim_time += dt
        move = scroll_speed * dt
        self.distance_since_arc += move

        if self.distance_since_arc >= self.next_arc_gap:
            self.distance_since_arc = 0.0
            spawn_x = float(settings.INTERNAL_WIDTH + 30)
            safe_lane = max(0, min(settings.NUM_LANES - 1, safe_lane))
            spawned = False

            # 1. Align jump arc or low slide line cleanly with an upcoming obstacle when available
            if obstacles:
                upcoming = [
                    o for o in obstacles
                    if spawn_x - 36 <= o.x <= spawn_x + 48 and o.escape in ("jump", "slide")
                ]
                if upcoming and self.rng.random() < 0.45:
                    target = self.rng.choice(upcoming)
                    if target.escape == "jump":
                        self.spawn_jump_arc_over(target, scroll_speed)
                    else:
                        # Low slide coin trail tucked cleanly under overhead hazard
                        self.spawn_arc(target.x - 10.0, target.lane, count=4, arc_height=0.0, spacing=14.0, base_offset=6.0)
                    spawned = True

            # 2. Otherwise spawn a neat straight running-height coin line on a clear lane
            if not spawned:
                lane = safe_lane
                if obstacles:
                    cands = [safe_lane] + [l for l in range(settings.NUM_LANES) if l != safe_lane]
                    for cand in cands:
                        blocked = any(
                            o.lane == cand and spawn_x - 24 <= o.x <= spawn_x + 96
                            for o in obstacles
                        )
                        if not blocked:
                            lane = cand
                            break
                count = self.rng.randint(4, 6)
                self.spawn_arc(spawn_x, lane, count=count, arc_height=0.0, spacing=15.0, base_offset=12.0)

            self.next_arc_gap = self.rng.uniform(95.0, 155.0)

        collected: List[Tuple[Coin, int]] = []
        p_cx = player_x
        p_cy = player_y - 11.0
        collect_rect = player_hitbox.inflate(7, 7)

        for coin in self.coins:
            coin.x -= move
            if magnet_active:
                dx = p_cx - coin.x
                dy = p_cy - coin.y
                dist = math.hypot(dx, dy)
                if 1.0 < dist <= self.MAGNET_RADIUS:
                    coin.magnetized = True
                    pull = 260.0 * dt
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
            lane = max(0, min(settings.NUM_LANES - 1, coin.lane))
            bob = math.sin(self.anim_time * 5.0 + coin.bob_phase) * 1.1
            cx = int(coin.x * scale_x)
            cy = int((coin.y + bob) * scale_y)

            # Ground shadow on the coin's lane for instant jump/lane depth clarity
            if not coin.magnetized:
                ground_y = int(settings.LANE_Y[lane] * scale_y)
                height_above = max(0.0, settings.LANE_Y[lane] - (coin.y + bob))
                sh_scale = max(0.4, 1.0 - height_above / 75.0)
                sw = max(3, int(7 * sh_scale * scale_x))
                sh = max(1, int(2.4 * sh_scale * scale_y))
                pygame.draw.ellipse(surf, (24, 30, 22), (cx - sw // 2, ground_y - sh // 2, sw, sh))

            if override is not None:
                sz = max(6, int(10 * s))
                surf.blit(pygame.transform.scale(override, (sz, sz)), (cx - sz // 2, cy - sz // 2))
                continue

            spin = abs(math.cos(self.anim_time * 5.0 + coin.bob_phase))
            rx = max(2, int((1.6 + 3.2 * spin) * scale_x))
            ry = max(3, int(4.6 * scale_y))
            if mode == "modern":
                glow_r = max(4, int(max(rx, ry) * 1.45))
                glow = self._glow_cache.get(glow_r)
                if glow is None:
                    glow = pygame.Surface((glow_r * 2 + 2, glow_r * 2 + 2), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (255, 224, 92, 46), (glow_r + 1, glow_r + 1), glow_r)
                    if len(self._glow_cache) < 48:
                        self._glow_cache[glow_r] = glow
                surf.blit(glow, (cx - glow_r - 1, cy - glow_r - 1))
                pygame.draw.ellipse(surf, (142, 86, 10), (cx - rx - 1, cy - ry - 1, rx * 2 + 2, ry * 2 + 2))
                pygame.draw.ellipse(surf, (252, 212, 58), (cx - rx, cy - ry, rx * 2, ry * 2))
                if rx >= 4:
                    pygame.draw.ellipse(surf, (218, 154, 24), (cx - rx + 2, cy - ry + 2, max(2, rx * 2 - 4), max(2, ry * 2 - 4)), 1)
                if rx >= 3:
                    pygame.draw.ellipse(surf, (255, 248, 186), (cx - rx // 2, cy - ry // 2, max(2, rx // 2), max(2, ry // 2)))
                if math.sin(self.anim_time * 6.0 + coin.bob_phase * 2.0) > 0.72:
                    sp = max(2, int(2.2 * s))
                    sx_p = cx + max(1, rx // 2)
                    sy_p = cy - max(1, ry // 2)
                    pygame.draw.line(surf, (255, 255, 240), (sx_p - sp, sy_p), (sx_p + sp, sy_p), 1)
                    pygame.draw.line(surf, (255, 255, 240), (sx_p, sy_p - sp), (sx_p, sy_p + sp), 1)
            else:
                pygame.draw.ellipse(surf, (148, 92, 16), (cx - rx - 1, cy - ry - 1, rx * 2 + 2, ry * 2 + 2))
                pygame.draw.ellipse(surf, (250, 214, 52), (cx - rx, cy - ry, rx * 2, ry * 2))
                pygame.draw.rect(surf, (255, 250, 198), (cx, cy - ry // 2, max(1, int(scale_x)), max(1, int(scale_y * 2))))
