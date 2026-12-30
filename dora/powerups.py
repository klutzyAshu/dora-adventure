"""Six richly textured power-ups (including Skateboard): spawning, timers, icons, and auras."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings


@dataclass
class PowerUpItem:
    kind: str
    lane: int
    x: float
    y: float
    collected: bool = False

    def get_hitbox(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - 8), int(self.y - 8), 16, 16)


class PowerUpManager:
    """Manages spawning, single active timed power-up, protection, and textured icons."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.items: List[PowerUpItem] = []
        self.spawn_interval: float = settings.POWERUP_SPAWN_INTERVAL
        # Start partially charged so players see their first power-up quickly (~5s)
        self.spawn_timer: float = max(0.0, self.spawn_interval - settings.POWERUP_FIRST_SPAWN_DELAY)
        self.active_kind: Optional[str] = None
        self.active_timer: float = 0.0
        self.active_duration: float = 0.0
        self.banner_message: str = ""
        self.banner_timer: float = 0.0
        self.anim_time: float = 0.0
        self.spawned_this_window: bool = False
        self._icon_cache: Dict[Tuple[str, int, str], pygame.Surface] = {}
        self._aura_cache: Dict[Tuple[Tuple[int, int, int], int], pygame.Surface] = {}

    def reset(self) -> None:
        self.items.clear()
        self.spawn_interval = settings.POWERUP_SPAWN_INTERVAL
        self.spawn_timer = max(0.0, self.spawn_interval - settings.POWERUP_FIRST_SPAWN_DELAY)
        self.active_kind = None
        self.active_timer = 0.0
        self.active_duration = 0.0
        self.banner_message = ""
        self.banner_timer = 0.0
        self.anim_time = 0.0
        self.spawned_this_window = False

    @property
    def speed_multiplier(self) -> float:
        if self.active_kind == "speed_boost":
            return 1.40
        if self.active_kind == "skateboard":
            return 1.20
        return 1.0

    @property
    def has_shield(self) -> bool:
        return self.active_kind == "shield" and self.active_timer > 0.0

    @property
    def has_skateboard(self) -> bool:
        return self.active_kind == "skateboard" and self.active_timer > 0.0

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

    def consume_protection(self) -> Optional[str]:
        """Consume active Shield or Skateboard on collision; returns kind or None."""
        if self.has_shield:
            self.consume_shield()
            return "shield"
        if self.has_skateboard:
            self.active_kind = None
            self.active_timer = 0.0
            self.active_duration = 0.0
            self.banner_message = "Board Saved You!"
            self.banner_timer = 1.8
            return "skateboard"
        return None

    def spawn_powerup(self, x: float, lane: int, kind: Optional[str] = None) -> PowerUpItem:
        lane = max(0, min(settings.NUM_LANES - 1, lane))
        chosen = kind or self.rng.choice(settings.POWERUP_TYPES)
        item = PowerUpItem(kind=chosen, lane=lane, x=x, y=float(settings.LANE_Y[lane] - 14))
        self.items.append(item)
        return item

    def update(
        self,
        dt: float,
        scroll_speed: float,
        player_hitbox: pygame.Rect,
        safe_lane: int = 0,
    ) -> List[Tuple[str, str]]:
        """Tick timers, move pickups, spawn regularly (~1 per 12s), return picked (kind, sound_id)."""
        self.anim_time += dt
        if self.banner_timer > 0.0:
            self.banner_timer = max(0.0, self.banner_timer - dt)

        if self.active_kind is not None:
            self.active_timer -= dt
            if self.active_timer <= 0.0:
                self.active_kind = None
                self.active_timer = 0.0
                self.active_duration = 0.0

        move = scroll_speed * dt
        picked: List[Tuple[str, str]] = []
        collect_rect = player_hitbox.inflate(8, 8)
        for item in self.items:
            item.x -= move
            if not item.collected and collect_rect.colliderect(item.get_hitbox()):
                item.collected = True
                self.activate(item.kind)
                picked.append((item.kind, str(settings.POWERUP_DEFS[item.kind]["sound"])))

        self.items = [i for i in self.items if not i.collected and i.x > -24]

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            if not self.items:
                self.spawn_powerup(float(settings.INTERNAL_WIDTH + 30), safe_lane)

        return picked

    def _get_aura(self, col: Tuple[int, int, int], radius: int) -> pygame.Surface:
        key = (col, radius)
        cached = self._aura_cache.get(key)
        if cached is not None:
            return cached
        sz = radius * 4 + 4
        surf = pygame.Surface((sz, sz), pygame.SRCALPHA)
        c = sz // 2
        pygame.draw.circle(surf, (*col, 42), (c, c), radius * 2)
        pygame.draw.circle(surf, (*col, 88), (c, c), int(radius * 1.45))
        pygame.draw.circle(surf, (255, 255, 255, 70), (c, c), int(radius * 1.1), max(1, radius // 6))
        if len(self._aura_cache) < 64:
            self._aura_cache[key] = surf
        return surf

    def _get_icon_surface(self, kind: str, radius: int, mode: str) -> pygame.Surface:
        key = (kind, radius, mode)
        cached = self._icon_cache.get(key)
        if cached is not None:
            return cached

        # Render high-detail emblem onto canonical 48x48 canvas then scale cleanly
        base_sz = 48
        badge = pygame.Surface((base_sz, base_sz), pygame.SRCALPHA)
        col = settings.POWERUP_DEFS[kind]["color"]
        dark = (max(0, int(col[0] * 0.48)), max(0, int(col[1] * 0.48)), max(0, int(col[2] * 0.48)))
        light = (min(255, int(col[0] * 0.55 + 115)), min(255, int(col[1] * 0.55 + 115)), min(255, int(col[2] * 0.55 + 115)))
        c = base_sz // 2
        outer = 21

        # Outer bezel badge (rounded octo-gem in retro/classic, glossy orb in modern)
        if mode == "modern":
            pygame.draw.circle(badge, (16, 18, 28, 245), (c, c), outer + 2)
            pygame.draw.circle(badge, dark, (c, c), outer)
            # Vertical gradient feel via stacked inner ellipses
            pygame.draw.circle(badge, col, (c, c - 1), outer - 2)
            pygame.draw.ellipse(badge, light, (c - 13, c - 18, 26, 14))
            pygame.draw.circle(badge, (255, 255, 255, 210), (c, c), outer - 1, 2)
        else:
            rect = pygame.Rect(4, 4, base_sz - 8, base_sz - 8)
            pygame.draw.rect(badge, (16, 18, 28), rect.inflate(4, 4), border_radius=8)
            pygame.draw.rect(badge, dark, rect, border_radius=7)
            inner = rect.inflate(-4, -4)
            pygame.draw.rect(badge, col, inner, border_radius=5)
            pygame.draw.rect(badge, light, (inner.x + 2, inner.y + 2, inner.w - 4, inner.h // 3), border_radius=3)
            pygame.draw.rect(badge, (255, 255, 255), inner, 2, border_radius=5)

        ink = (20, 22, 32)
        # Detailed textured icon art per power-up
        if kind == "speed_boost":
            # Winged electric bolt with bright white core
            wing_pts = [(11, 21), (20, 17), (22, 23), (14, 27)]
            pygame.draw.polygon(badge, ink, [(x + 1, y + 1) for x, y in wing_pts])
            pygame.draw.polygon(badge, (255, 250, 214), wing_pts)
            bolt = [(27, 9), (16, 26), (24, 26), (19, 39), (34, 21), (26, 21)]
            pygame.draw.polygon(badge, ink, [(x + 1, y + 2) for x, y in bolt])
            pygame.draw.polygon(badge, (255, 255, 255), bolt)
            pygame.draw.polygon(badge, (255, 212, 42), [(26, 12), (19, 24), (25, 24), (22, 34), (31, 22), (25, 22)])
            pygame.draw.line(badge, (255, 255, 255), (25, 13), (20, 23), 2)

        elif kind == "shield":
            # Faceted royal heater shield with silver bevel & gem crest
            outer_s = [(c, 9), (35, 14), (33, 28), (c, 39), (15, 28), (13, 14)]
            pygame.draw.polygon(badge, ink, [(x, y + 1) for x, y in outer_s])
            pygame.draw.polygon(badge, (236, 246, 255), outer_s)
            left_f = [(c, 12), (16, 16), (18, 27), (c, 36)]
            right_f = [(c, 12), (32, 16), (30, 27), (c, 36)]
            pygame.draw.polygon(badge, (96, 238, 255), left_f)
            pygame.draw.polygon(badge, (32, 164, 214), right_f)
            pygame.draw.polygon(badge, (255, 255, 255), [(c, 18), (c + 5, 24), (c, 30), (c - 5, 24)])
            pygame.draw.polygon(badge, (186, 252, 255), [(c, 20), (c + 3, 24), (c, 28), (c - 3, 24)])
            pygame.draw.line(badge, (255, 255, 255), (18, 17), (19, 24), 2)

        elif kind == "skateboard":
            # Tilted sculpted skateboard deck with pink stripe, grip rim, trucks & glossy wheels
            deck = [(9, 24), (15, 21), (34, 15), (39, 16), (37, 21), (15, 28)]
            pygame.draw.polygon(badge, ink, [(x, y + 2) for x, y in deck])
            pygame.draw.polygon(badge, (36, 44, 52), deck)
            pygame.draw.polygon(badge, (58, 224, 172), [(11, 24), (15, 22), (33, 16), (37, 17), (35, 20), (15, 26)])
            pygame.draw.line(badge, (252, 108, 146), (14, 25), (34, 18), 3)
            pygame.draw.line(badge, (255, 255, 255), (13, 22), (34, 15), 1)
            for wx, wy in ((18, 30), (31, 26)):
                pygame.draw.rect(badge, (180, 192, 206), (wx - 3, wy - 5, 6, 4))
                pygame.draw.circle(badge, ink, (wx, wy), 5)
                pygame.draw.circle(badge, (255, 224, 72), (wx, wy), 4)
                pygame.draw.circle(badge, (255, 252, 218), (wx - 1, wy - 1), 2)

        elif kind == "coin_magnet":
            # Glossy horseshoe magnet with metallic pole tips & electric arcs
            # Shadow
            pygame.draw.arc(badge, ink, (12, 13, 24, 26), math.pi * 0.92, math.pi * 2.08, 8)
            pygame.draw.rect(badge, ink, (12, 12, 8, 14))
            pygame.draw.rect(badge, ink, (28, 12, 8, 14))
            # Body
            pygame.draw.arc(badge, (238, 52, 118), (12, 12, 24, 24), math.pi, math.pi * 2.0, 6)
            pygame.draw.rect(badge, (238, 52, 118), (12, 16, 6, 10))
            pygame.draw.rect(badge, (238, 52, 118), (30, 16, 6, 10))
            # Silver magnetic tips
            pygame.draw.rect(badge, (226, 236, 248), (12, 11, 6, 6), border_radius=1)
            pygame.draw.rect(badge, (226, 236, 248), (30, 11, 6, 6), border_radius=1)
            pygame.draw.line(badge, (255, 255, 255), (13, 12), (17, 12), 1)
            pygame.draw.line(badge, (255, 255, 255), (31, 12), (35, 12), 1)
            # Electric field sparks above poles
            pygame.draw.lines(badge, (255, 244, 132), False, [(19, 10), (24, 7), (29, 10)], 2)
            pygame.draw.circle(badge, (255, 255, 255), (24, 7), 2)

        elif kind == "fox_repellent":
            # Glowing emerald ward flask with cork, bubbles & crisp shield rune
            pygame.draw.rect(badge, ink, (19, 8, 10, 6), border_radius=2)
            pygame.draw.rect(badge, (172, 116, 66), (20, 9, 8, 4), border_radius=1)
            pygame.draw.rect(badge, (220, 252, 238), (18, 13, 12, 6))
            pygame.draw.circle(badge, ink, (c, 28), 12)
            pygame.draw.circle(badge, (226, 255, 242), (c, 28), 10)
            pygame.draw.circle(badge, (42, 212, 98), (c, 29), 8)
            pygame.draw.ellipse(badge, (132, 255, 158), (18, 22, 12, 6))
            pygame.draw.circle(badge, (255, 255, 255), (20, 24), 2)
            pygame.draw.circle(badge, (220, 255, 212), (27, 29), 2)
            # Ward chevron inside flask
            pygame.draw.lines(badge, (14, 76, 34), False, [(20, 31), (c, 26), (28, 31)], 2)

        else:  # double_coins
            # Stacked gleaming gold coins + crisp 2x badge
            for ox, oy in ((-5, 2), (4, -1)):
                pygame.draw.circle(badge, ink, (c + ox, c + oy + 1), 11)
                pygame.draw.circle(badge, (214, 146, 24), (c + ox, c + oy), 10)
                pygame.draw.circle(badge, (255, 216, 68), (c + ox, c + oy), 8)
                pygame.draw.circle(badge, (255, 248, 178), (c + ox - 2, c + oy - 3), 3)
            # Crisp dark-outlined "2x" emblem
            pygame.draw.rect(badge, (32, 22, 12), (14, 27, 20, 11), border_radius=4)
            pygame.draw.rect(badge, (255, 232, 92), (15, 28, 18, 9), border_radius=3)
            # Mini pixel "2" and "x"
            p_ink = (42, 24, 10)
            pygame.draw.lines(badge, p_ink, False, [(18, 30), (22, 30), (22, 32), (18, 32), (18, 35), (22, 35)], 2)
            pygame.draw.line(badge, p_ink, (25, 30), (29, 35), 2)
            pygame.draw.line(badge, p_ink, (29, 30), (25, 35), 2)

        # Glossy top-left glint dot
        pygame.draw.circle(badge, (255, 255, 255, 215), (14, 13), 2)

        target_sz = max(12, radius * 2 + 4)
        scaled = (
            pygame.transform.smoothscale(badge, (target_sz, target_sz))
            if mode == "modern"
            else pygame.transform.scale(badge, (target_sz, target_sz))
        )
        if len(self._icon_cache) < 128:
            self._icon_cache[key] = scaled
        return scaled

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
        icon = self._get_icon_surface(kind, radius, mode)
        surf.blit(icon, (cx - icon.get_width() // 2, cy - icon.get_height() // 2))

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
            lane = max(0, min(settings.NUM_LANES - 1, item.lane))
            bob = math.sin(self.anim_time * 4.8 + item.x * 0.08) * 2.5
            cx = int(item.x * scale_x)
            cy = int((item.y + bob) * scale_y)
            rad = max(6, int(8.2 * s))
            col = settings.POWERUP_DEFS[item.kind]["color"]

            # Ground shadow scaling subtly with bob height
            gy = int(settings.LANE_Y[lane] * scale_y)
            sh_scale = 1.0 - bob * 0.05
            sw = max(6, int(13 * scale_x * sh_scale))
            pygame.draw.ellipse(surf, (18, 22, 18), (cx - sw // 2, gy - max(1, int(scale_y)), sw, max(2, int(2.8 * scale_y))))

            # Soft glowing halo + pulsing ring so pickups pop clearly even in dark biomes
            pulse = 1.0 + 0.16 * math.sin(self.anim_time * 6.5)
            aura = self._get_aura(col, max(6, int(rad * pulse)))
            surf.blit(aura, (cx - aura.get_width() // 2, cy - aura.get_height() // 2))

            self.draw_icon(surf, item.kind, cx, cy, rad, mode=mode, loader=loader)

            # Orbiting tiny sparkle glints
            for k in range(2):
                ang = self.anim_time * 3.4 + k * math.pi + item.x * 0.04
                ox = cx + int(math.cos(ang) * (rad + 4 * s))
                oy = cy + int(math.sin(ang) * (rad * 0.72 + 2 * s))
                sr = max(1, int(1.6 * s))
                pygame.draw.circle(surf, (255, 255, 255), (ox, oy), sr)
