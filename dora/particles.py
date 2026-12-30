"""Pooled particle system supporting retro8, classic16, and modern rendering."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame

from dora import settings


@dataclass
class Particle:
    active: bool = False
    kind: str = "dust"
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    life: float = 0.0
    max_life: float = 1.0
    size: float = 2.0
    color: Tuple[int, int, int] = (255, 255, 255)
    phase: float = 0.0


@dataclass
class FloatingText:
    text: str
    x: float
    y: float
    vy: float
    life: float
    max_life: float
    color: Tuple[int, int, int]


class ParticlePool:
    """Fixed-capacity particle emitter pool with ambient stage effects."""

    def __init__(self, max_particles: int = 180, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.max_particles = max_particles
        self.pool: List[Particle] = [Particle() for _ in range(max_particles)]
        self.floating_texts: List[FloatingText] = []
        self.ambient_timer: float = 0.0
        self.wind_time: float = 0.0
        self._sprite_cache: dict[tuple, pygame.Surface] = {}

    def reset(self) -> None:
        for p in self.pool:
            p.active = False
        self.floating_texts.clear()
        self.ambient_timer = 0.0
        self.wind_time = 0.0

    def _acquire(self) -> Particle | None:
        for p in self.pool:
            if not p.active:
                return p
        return None

    def active_count(self) -> int:
        return sum(1 for p in self.pool if p.active)

    def spawn(
        self,
        kind: str,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        size: float,
        color: Tuple[int, int, int],
    ) -> None:
        p = self._acquire()
        if p is None:
            return
        p.active = True
        p.kind = kind
        p.x = x
        p.y = y
        p.vx = vx
        p.vy = vy
        p.life = life
        p.max_life = max(0.05, life)
        p.size = size
        p.color = color
        p.phase = self.rng.uniform(0.0, math.tau)

    def emit_sparkles(self, x: float, y: float, color: Tuple[int, int, int] = (255, 224, 92), count: int = 8) -> None:
        for _ in range(count):
            ang = self.rng.uniform(0.0, math.tau)
            spd = self.rng.uniform(22.0, 68.0)
            self.spawn("sparkle", x, y, math.cos(ang) * spd, math.sin(ang) * spd - 14.0, 0.45, 2.0, color)

    def emit_dust(self, x: float, y: float, color: Tuple[int, int, int] = (196, 178, 146), count: int = 5) -> None:
        for _ in range(count):
            self.spawn(
                "dust",
                x + self.rng.uniform(-4.0, 4.0),
                y + self.rng.uniform(-2.0, 1.0),
                self.rng.uniform(-36.0, -8.0),
                self.rng.uniform(-24.0, -6.0),
                self.rng.uniform(0.25, 0.48),
                self.rng.uniform(1.5, 2.8),
                color,
            )

    def emit_mud_splash(self, x: float, y: float, count: int = 6) -> None:
        for _ in range(count):
            self.spawn(
                "mud",
                x,
                y,
                self.rng.uniform(-45.0, 18.0),
                self.rng.uniform(-52.0, -18.0),
                0.42,
                2.0,
                (92, 74, 48),
            )

    def emit_boost_trail(self, x: float, y: float, count: int = 3) -> None:
        for _ in range(count):
            col = self.rng.choice([(72, 240, 255), (255, 224, 72), (255, 255, 255)])
            self.spawn(
                "sparkle",
                x - self.rng.uniform(4.0, 10.0),
                y - self.rng.uniform(2.0, 18.0),
                self.rng.uniform(-90.0, -40.0),
                self.rng.uniform(-16.0, 16.0),
                self.rng.uniform(0.18, 0.34),
                self.rng.uniform(1.8, 2.8),
                col,
            )

    def emit_text(self, text: str, x: float, y: float, color: Tuple[int, int, int] = (255, 236, 108)) -> None:
        self.floating_texts.append(FloatingText(text=text, x=x, y=y, vy=-26.0, life=0.75, max_life=0.75, color=color))

    def update(
        self,
        dt: float,
        stage_particle_type: str,
        scroll_speed: float,
        enabled: bool = True,
        low_end: bool = False,
        reduced_motion: bool = False,
    ) -> None:
        cap = self.max_particles // 2 if low_end else self.max_particles
        self.wind_time += dt
        gust = 0.0 if reduced_motion else math.sin(self.wind_time * 0.85) * 18.0 + math.sin(self.wind_time * 1.9) * 8.0
        if enabled and not reduced_motion:
            self.ambient_timer += dt
            interval = 0.16 if low_end else 0.08
            if self.ambient_timer >= interval and self.active_count() < cap:
                self.ambient_timer = 0.0
                self._spawn_ambient(stage_particle_type, scroll_speed)

        for p in self.pool:
            if not p.active:
                continue
            p.life -= dt
            if p.life <= 0.0:
                p.active = False
                continue
            p.phase += dt * 4.5
            if p.kind == "petal":
                p.x += (p.vx - abs(gust) * 0.55 + math.sin(p.phase) * 16.0) * dt
                p.y += (p.vy + math.cos(p.phase * 0.8) * 6.0) * dt
            elif p.kind == "firefly":
                p.x += (p.vx - gust * 0.25) * dt
                p.y += (p.vy + math.sin(p.phase) * 12.0) * dt
            elif p.kind in ("mud", "sparkle"):
                p.vy += 90.0 * dt
                p.x += p.vx * dt
                p.y += p.vy * dt
            else:
                p.x += (p.vx - abs(gust) * 0.35) * dt
                p.y += p.vy * dt
            if p.x < -12 or p.y > settings.INTERNAL_HEIGHT + 10:
                p.active = False

        alive_texts: List[FloatingText] = []
        for ft in self.floating_texts:
            ft.life -= dt
            ft.y += ft.vy * dt
            if ft.life > 0.0:
                alive_texts.append(ft)
        self.floating_texts = alive_texts

    def _spawn_ambient(self, ptype: str, scroll_speed: float) -> None:
        w = float(settings.INTERNAL_WIDTH)
        if ptype == "petal":
            self.spawn(
                "petal",
                self.rng.uniform(0.0, w + 30.0),
                -4.0,
                -scroll_speed * 0.25 - 12.0,
                self.rng.uniform(18.0, 34.0),
                4.2,
                2.0,
                self.rng.choice([(255, 198, 220), (248, 152, 188), (255, 226, 236)]),
            )
        elif ptype == "firefly":
            self.spawn(
                "firefly",
                w + 6.0,
                self.rng.uniform(30.0, settings.PATH_TOP_Y + 20.0),
                -scroll_speed * 0.22,
                self.rng.uniform(-4.0, 4.0),
                5.0,
                2.0,
                self.rng.choice([(200, 255, 132), (168, 244, 198)]),
            )
        elif ptype == "leaf":
            self.spawn(
                "petal",
                w + 6.0,
                self.rng.uniform(8.0, 90.0),
                -scroll_speed * 0.35,
                self.rng.uniform(14.0, 28.0),
                3.6,
                2.0,
                self.rng.choice([(112, 196, 68), (156, 218, 92)]),
            )
        elif ptype == "mist":
            self.spawn(
                "dust",
                w + 16.0,
                self.rng.uniform(84.0, 126.0),
                -scroll_speed * 0.18,
                self.rng.uniform(-2.0, 2.0),
                4.5,
                4.5,
                (144, 178, 156),
            )
        elif ptype == "dust":
            self.spawn(
                "dust",
                w + 8.0,
                self.rng.uniform(88.0, 166.0),
                -scroll_speed * 0.48,
                self.rng.uniform(-6.0, 2.0),
                2.4,
                2.0,
                (238, 206, 128),
            )
        elif ptype == "snow":
            self.spawn(
                "petal",
                self.rng.uniform(0.0, w + 30.0),
                -4.0,
                -scroll_speed * 0.22 - 8.0,
                self.rng.uniform(20.0, 38.0),
                4.2,
                2.0,
                self.rng.choice([(244, 250, 255), (212, 236, 255)]),
            )
        elif ptype == "ember":
            self.spawn(
                "sparkle",
                self.rng.uniform(0.0, w + 20.0),
                self.rng.uniform(70.0, 170.0),
                -scroll_speed * 0.30,
                self.rng.uniform(-42.0, -18.0),
                2.0,
                1.8,
                self.rng.choice([(255, 168, 42), (255, 98, 32), (255, 232, 92)]),
            )
        elif ptype == "ender":
            self.spawn(
                "firefly",
                w + 6.0,
                self.rng.uniform(20.0, 150.0),
                -scroll_speed * 0.24,
                self.rng.uniform(-10.0, 10.0),
                4.0,
                2.0,
                self.rng.choice([(224, 108, 252), (172, 82, 224), (248, 198, 255)]),
            )
        elif ptype == "spore":
            self.spawn(
                "firefly",
                self.rng.uniform(0.0, w + 24.0),
                self.rng.uniform(14.0, 120.0),
                -scroll_speed * 0.16,
                self.rng.uniform(6.0, 18.0),
                4.4,
                1.9,
                self.rng.choice([(252, 224, 108), (138, 248, 164), (248, 148, 222)]),
            )
        else:  # spark / ember
            self.spawn(
                "sparkle",
                w + 6.0,
                self.rng.uniform(40.0, 118.0),
                -scroll_speed * 0.3,
                self.rng.uniform(-16.0, -4.0),
                2.2,
                1.8,
                (252, 204, 108),
            )

    def draw(
        self,
        surf: pygame.Surface,
        scale_x: float,
        scale_y: float,
        mode: str,
        font=None,
    ) -> None:
        s = (scale_x + scale_y) * 0.5
        for p in self.pool:
            if not p.active:
                continue
            px = int(p.x * scale_x)
            py = int(p.y * scale_y)
            alpha_ratio = max(0.0, min(1.0, p.life / p.max_life))
            if mode == "retro8":
                sz = max(1, min(2, int(round(p.size * 0.7))))
                pygame.draw.rect(surf, p.color, (px, py, sz, sz))
            elif mode == "classic16":
                sz = max(2, int(round(p.size * s * 0.75)))
                pygame.draw.rect(surf, p.color, (px, py, sz, sz))
            else:
                rad = max(1, int(p.size * s * 0.65))
                if p.kind == "firefly":
                    twinkle = 0.65 + 0.35 * math.sin(p.phase * 1.4)
                    key = ("firefly", p.color, rad)
                    spr = self._sprite_cache.get(key)
                    if spr is None:
                        spr = pygame.Surface((rad * 4 + 2, rad * 4 + 2), pygame.SRCALPHA)
                        pygame.draw.circle(spr, (*p.color, 95), (rad * 2 + 1, rad * 2 + 1), rad * 2)
                        pygame.draw.circle(spr, (240, 255, 220, 235), (rad * 2 + 1, rad * 2 + 1), max(1, rad // 2))
                        if len(self._sprite_cache) < 256:
                            self._sprite_cache[key] = spr
                    spr.set_alpha(int(255 * twinkle))
                    surf.blit(spr, (px - rad * 2 - 1, py - rad * 2 - 1))
                elif p.kind == "petal":
                    key = ("petal", p.color, rad)
                    spr = self._sprite_cache.get(key)
                    if spr is None:
                        pw = max(3, rad * 3)
                        ph = max(2, int(rad * 1.8))
                        spr = pygame.Surface((pw + 2, ph + 2), pygame.SRCALPHA)
                        pygame.draw.ellipse(spr, (*p.color, 215), (1, 1, pw, ph))
                        if len(self._sprite_cache) < 256:
                            self._sprite_cache[key] = spr
                    surf.blit(spr, (px - spr.get_width() // 2, py - spr.get_height() // 2))
                else:
                    key = ("dot", p.color, rad)
                    spr = self._sprite_cache.get(key)
                    if spr is None:
                        spr = pygame.Surface((rad * 2 + 2, rad * 2 + 2), pygame.SRCALPHA)
                        pygame.draw.circle(spr, (*p.color, 195), (rad + 1, rad + 1), rad)
                        if len(self._sprite_cache) < 256:
                            self._sprite_cache[key] = spr
                    surf.blit(spr, (px - rad - 1, py - rad - 1))

        if font is not None:
            for ft in self.floating_texts:
                lbl = font.render(ft.text, mode == "modern", ft.color)
                surf.blit(lbl, (int(ft.x * scale_x - lbl.get_width() / 2), int(ft.y * scale_y)))
