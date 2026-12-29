"""Five power-ups: spawning, active timer, replacement, effects, and icons."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

import pygame

import settings


@dataclass
class PowerUpItem:
    kind: str
    lane: int
    x: float
    y: float
    collected: bool = False

    def get_hitbox(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 7), int(self.y - 7), 14, 14)


class PowerUpManager:
    """Manages spawning, single active timed power-up, and effect queries."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.items: List[PowerUpItem] = []
        self.spawn_timer: float = 0.0
        self.spawn_interval: float = settings.POWERUP_SPAWN_INTERVAL
        self.active_kind: Optional[str] = None
        self.active_timer: float = 0.0
        self.active_duration: float = 0.0
        self.banner_message: str = ""
        self.banner_timer: float = 0.0
        self.anim_time: float = 0.0
        self.spawned_this_window: bool = False

    def reset(self) -> None:
        self.items.clear()
        self.spawn_timer = 0.0
        self.active_kind = None
        self.active_timer = 0.0
        self.active_duration = 0.0
        self.banner_message = ""
        self.banner_timer = 0.0
        self.anim_time = 0.0
        self.spawned_this_window = False

    @property
    def speed_multiplier(self) -> float:
        return 1.40 if self.active_kind == "speed_boost" else 1.0

    @property
    def has_shield(self) -> bool:
        return self.active_kind == "shield" and self.active_timer > 0.0

    @property
    def has_magnet(self) -> bool:
        return self.active_kind == "coin_magnet" and self.active_timer > 0.0

    @property
    def has_double_coins(self) -> bool:
        return self.active_kind == "double_coins" and self.active_timer > 0.0

    @property
    def has_repellent(self) -> bool:
        return self.active_kind == "fox_repellent" and self.active_timer > 0.0

    @property
    def remaining_ratio(self) -> float:
        if not self.active_kind or self.active_duration <= 0.0:
            return 0.0
        return max(0.0, min(1.0, self.active_timer / self.active_duration))

    def activate(self, kind: str) -> str:
        """Activate a power-up, replacing any currently active one."""
        spec = settings.POWERUP_DEFS[kind]
        replaced = self.active_kind is not None
        self.active_kind = kind
        self.active_duration = float(spec["duration"])
        self.active_timer = self.active_duration
        if replaced:
            self.banner_message = f"{spec['label']}!"
        else:
            self.banner_message = f"{spec['label']} Active!"
        self.banner_timer = 2.0
        return self.banner_message

    def consume_shield(self) -> bool:
        """Break active shield if present; returns True if hit was absorbed."""
        if self.has_shield:
            self.active_kind = None
            self.active_timer = 0.0
            self.active_duration = 0.0
            self.banner_message = "Shield Broken!"
            self.banner_timer = 1.6
            return True
        return False

    def spawn_powerup(self, x: float, lane: int, kind: Optional[str] = None) -> PowerUpItem:
        chosen = kind or self.rng.choice(settings.POWERUP_TYPES)
        item = PowerUpItem(kind=chosen, lane=lane, x=x, y=float(settings.LANE_Y[lane] - 14))
        self.items.append(item)
        return item

    def update(
        self,
        dt: float,
        scroll_speed: float,
        player_hitbox: pygame.Rect,
        safe_lane: int = 1,
    ) -> List[Tuple[str, str]]:
        """Tick timers, move pickups, spawn ~1 per 25s, return picked (kind, sound_id) list."""
        self.anim_time += dt
        if self.banner_timer > 0.0:
            self.banner_timer = max(0.0, self.banner_timer - dt)

        if self.active_kind is not None:
            self.active_timer -= dt
            if self.active_timer <= 0.0:
                self.active_kind = None
                self.active_timer = 0.0
                self.active_duration = 0.0

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            # Never spawn two power-ups in the same visible window
            if not self.items:
                self.spawn_powerup(float(settings.INTERNAL_WIDTH + 30), safe_lane)

        move = scroll_speed * dt
        picked: List[Tuple[str, str]] = []
        collect_rect = player_hitbox.inflate(6, 6)
        for item in self.items:
            item.x -= move
            if not item.collected and collect_rect.colliderect(item.get_hitbox()):
                item.collected = True
                self.activate(item.kind)
                picked.append((item.kind, str(settings.POWERUP_DEFS[item.kind]["sound"])))

        self.items = [i for i in self.items if not i.collected and i.x > -24]
        return picked

    def draw_icon(
        self,
        surf: pygame.Surface,
        kind: str,
        cx: int,
        cy: int,
        radius: int,
        mode: str = "retro8",
        loader=None,
    ) -> None:
        override = loader.load_image(f"powerups/{kind}.png") if loader else None
        if override is not None:
            sz = max(8, radius * 2)
            surf.blit(pygame.transform.scale(override, (sz, sz)), (cx - sz // 2, cy - sz // 2))
            return
        col = settings.POWERUP_DEFS[kind]["color"]
        if mode == "modern":
            pygame.draw.circle(surf, (18, 22, 32), (cx, cy), radius + 1)
            pygame.draw.circle(surf, col, (cx, cy), radius)
        else:
            pygame.draw.rect(surf, (18, 22, 32), (cx - radius - 1, cy - radius - 1, radius * 2 + 2, radius * 2 + 2))
            pygame.draw.rect(surf, col, (cx - radius, cy - radius, radius * 2, radius * 2))
        # Distinct glyph inside icon
        ink = (20, 20, 26)
        r2 = max(2, radius // 2)
        if kind == "speed_boost":
            pygame.draw.polygon(surf, ink, [(cx - r2, cy + r2), (cx + 1, cy - r2), (cx, cy), (cx + r2, cy - 1), (cx - 1, cy + r2)])
        elif kind == "shield":
            pygame.draw.polygon(surf, ink, [(cx, cy - r2), (cx + r2, cy - 1), (cx + r2 - 1, cy + r2), (cx, cy + r2 + 1), (cx - r2 + 1, cy + r2), (cx - r2, cy - 1)])
        elif kind == "coin_magnet":
            pygame.draw.arc(surf, ink, (cx - r2, cy - r2, r2 * 2, r2 * 2), 0.0, math.pi, max(1, radius // 3))
        elif kind == "fox_repellent":
            pygame.draw.line(surf, ink, (cx - r2, cy - r2), (cx + r2, cy + r2), max(1, radius // 3))
            pygame.draw.line(surf, ink, (cx + r2, cy - r2), (cx - r2, cy + r2), max(1, radius // 3))
        else:  # double_coins
            pygame.draw.circle(surf, ink, (cx - max(1, r2 // 2), cy), max(1, r2 // 2))
            pygame.draw.circle(surf, ink, (cx + max(1, r2 // 2), cy), max(1, r2 // 2))

    def draw(
        self,
        surf: pygame.Surface,
        scale_x: float,
        scale_y: float,
        mode: str = "retro8",
        loader=None,
    ) -> None:
        s = (scale_x + scale_y) * 0.5
        for item in self.items:
            bob = math.sin(self.anim_time * 5.0 + item.x * 0.08) * 2.5
            cx = int(item.x * scale_x)
            cy = int((item.y + bob) * scale_y)
            rad = max(5, int(6.5 * s))
            self.draw_icon(surf, item.kind, cx, cy, rad, mode=mode, loader=loader)
