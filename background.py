"""Layered parallax backgrounds for all 6 stages and all 3 graphics modes."""
from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

import pygame

import settings
from sprites.loader import SpriteLoader
from stages import StageDef


class BackgroundRenderer:
    """Renders 3+ parallax layers per stage and mode with smooth stage crossfades."""

    def __init__(self, loader: Optional[SpriteLoader] = None) -> None:
        self.loader = loader
        self.scroll_x: float = 0.0
        self.anim_time: float = 0.0
        self._sky_cache: Dict[Tuple[str, int, int, str], pygame.Surface] = {}
        self.prev_stage: Optional[StageDef] = None
        self.crossfade_t: float = 1.0  # 1.0 = fully on current stage

    def reset(self) -> None:
        self.scroll_x = 0.0
        self.prev_stage = None
        self.crossfade_t = 1.0

    def trigger_crossfade(self, from_stage: StageDef) -> None:
        self.prev_stage = from_stage
        self.crossfade_t = 0.0

    def update(self, dt: float, scroll_speed: float) -> None:
        self.scroll_x += scroll_speed * dt
        self.anim_time += dt
        if self.crossfade_t < 1.0:
            self.crossfade_t = min(1.0, self.crossfade_t + dt / 1.0)
            if self.crossfade_t >= 1.0:
                self.prev_stage = None

    def _get_sky(self, stage: StageDef, w: int, h: int, mode: str) -> pygame.Surface:
        key = (stage.id, w, h, mode)
        cached = self._sky_cache.get(key)
        if cached is not None:
            return cached
        surf = pygame.Surface((w, h))
        horizon = int(h * (settings.PATH_TOP_Y / settings.INTERNAL_HEIGHT))
        if mode == "retro8":
            surf.fill(stage.retro_sky)
            # Subtle 2-band horizon stripe for strict retro palette
            pygame.draw.rect(surf, stage.far_color, (0, max(0, horizon - 18), w, 18))
        elif mode == "classic16":
            bands = 8
            band_h = max(1, horizon // bands + 1)
            for i in range(bands):
                t = i / max(1, bands - 1)
                col = _lerp_color(stage.sky_top, stage.sky_bottom, t)
                pygame.draw.rect(surf, col, (0, i * band_h, w, band_h + 1))
        else:
            for y in range(horizon):
                t = y / max(1, horizon - 1)
                col = _lerp_color(stage.sky_top, stage.sky_bottom, t)
                pygame.draw.line(surf, col, (0, y), (w, y))
        self._sky_cache[key] = surf
        return surf

    def draw(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        mode: str = "retro8",
        low_end: bool = False,
        reduced_motion: bool = False,
    ) -> None:
        if self.prev_stage is not None and self.crossfade_t < 1.0:
            self._draw_single(surf, self.prev_stage, mode, low_end, reduced_motion)
            overlay = pygame.Surface(surf.get_size())
            self._draw_single(overlay, stage, mode, low_end, reduced_motion)
            overlay.set_alpha(int(255 * self.crossfade_t))
            surf.blit(overlay, (0, 0))
            return
        self._draw_single(surf, stage, mode, low_end, reduced_motion)

    def _draw_single(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        mode: str,
        low_end: bool,
        reduced_motion: bool,
    ) -> None:
        w, h = surf.get_size()
        sx = w / settings.INTERNAL_WIDTH
        sy = h / settings.INTERNAL_HEIGHT

        # Layer 0: optional PNG override or cached sky
        override = self.loader.load_image(f"backgrounds/{stage.id}/sky.png") if self.loader else None
        if override is not None:
            surf.blit(pygame.transform.scale(override, (w, h)), (0, 0))
        else:
            surf.blit(self._get_sky(stage, w, h, mode), (0, 0))

        # Sun / Moon / atmospheric celestial anchor
        if stage.id == "midnight":
            mx, my = int(252 * sx), int(28 * sy)
            rad = max(4, int(13 * sy))
            if mode == "modern":
                glow = pygame.Surface((rad * 4, rad * 4), pygame.SRCALPHA)
                pygame.draw.circle(glow, (212, 224, 255, 50), (rad * 2, rad * 2), rad * 2)
                surf.blit(glow, (mx - rad * 2, my - rad * 2))
            pygame.draw.circle(surf, (238, 242, 222), (mx, my), rad)
            pygame.draw.circle(surf, (198, 206, 188), (mx - max(1, int(3 * sx)), my - max(1, int(2 * sy))), max(1, int(3 * sy)))
            # Twinkling stars
            for i in range(18):
                tx = int(((i * 53 + 17) % 320) * sx)
                ty = int(((i * 29 + 7) % 72) * sy)
                if mode == "modern" and not reduced_motion:
                    b = 180 + int(65 * math.sin(self.anim_time * 2.5 + i))
                else:
                    b = 220
                pygame.draw.rect(surf, (b, b, 250), (tx, ty, max(1, int(sx)), max(1, int(sy))))
        elif stage.id in ("plains", "jungle", "cherry"):
            sun_col = (255, 242, 168) if stage.id != "cherry" else (255, 222, 232)
            pygame.draw.circle(surf, sun_col, (int(262 * sx), int(26 * sy)), max(4, int(11 * sy)))

        # Layer 1: Far parallax (0.15x)
        far_off = (self.scroll_x * 0.15) % 80.0
        self._draw_far_layer(surf, stage, far_off, sx, sy, mode)

        # Layer 2: Mid parallax (0.35x)
        mid_off = (self.scroll_x * 0.35) % 96.0
        self._draw_mid_layer(surf, stage, mid_off, sx, sy, mode, reduced_motion)

        # Layer 3: Near parallax decorations (0.65x) - disabled on low_end
        if not low_end:
            near_off = (self.scroll_x * 0.65) % 64.0
            self._draw_near_layer(surf, stage, near_off, sx, sy, mode, reduced_motion)

        # Ground & three-lane running path
        path_top = int(settings.PATH_TOP_Y * sy)
        ground_col = stage.retro_ground if mode == "retro8" else stage.ground_color
        pygame.draw.rect(surf, ground_col, (0, path_top, w, h - path_top))
        pygame.draw.line(surf, stage.accent_color, (0, path_top), (w, path_top), max(1, int(sy)))

        lane_dash_off = (self.scroll_x * 1.0) % 32.0
        for lane_y in settings.LANE_Y:
            ly = int(lane_y * sy)
            pygame.draw.line(surf, stage.lane_color, (0, ly), (w, ly), max(1, int(sy)))
            x = -lane_dash_off
            while x < settings.INTERNAL_WIDTH:
                pygame.draw.line(
                    surf,
                    stage.accent_color,
                    (int(x * sx), int((lane_y + 1) * sy)),
                    (int((x + 10) * sx), int((lane_y + 1) * sy)),
                    max(1, int(sy * 0.6)),
                )
                x += 32.0

        # Subtle swamp puddles or midnight glowing mushrooms on path edge
        if not low_end:
            if stage.id == "swamp":
                fog = pygame.Surface((w, int(24 * sy)), pygame.SRCALPHA)
                fog.fill((120, 168, 134, 42 if mode == "modern" else 28))
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 14) * sy)))
            elif stage.id == "midnight":
                mx = -(self.scroll_x * 0.85) % 72.0
                while mx < settings.INTERNAL_WIDTH + 16:
                    px, py = int(mx * sx), int((settings.PATH_TOP_Y - 2) * sy)
                    pygame.draw.rect(surf, (198, 206, 198), (px, py - int(3 * sy), max(1, int(2 * sx)), max(2, int(4 * sy))))
                    pygame.draw.circle(surf, (124, 248, 196), (px + int(sx), py - int(4 * sy)), max(2, int(3 * sx)))
                    mx += 72.0

    def _draw_far_layer(
        self, surf: pygame.Surface, stage: StageDef, offset: float, sx: float, sy: float, mode: str
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        x = -offset
        while x < settings.INTERNAL_WIDTH + 80:
            if stage.id == "plains":
                pygame.draw.ellipse(surf, stage.far_color, (int(x * sx), int(58 * sy), int(92 * sx), int(64 * sy)))
            elif stage.id == "village":
                # Distant gabled village houses
                hx = int(x * sx)
                pygame.draw.rect(surf, stage.far_color, (hx + int(8 * sx), int(66 * sy), int(32 * sx), base_y - int(66 * sy)))
                pygame.draw.polygon(
                    surf,
                    stage.near_color,
                    [(hx + int(4 * sx), int(68 * sy)), (hx + int(24 * sx), int(48 * sy)), (hx + int(44 * sx), int(68 * sy))],
                )
            elif stage.id == "swamp":
                pygame.draw.ellipse(surf, stage.far_color, (int(x * sx), int(66 * sy), int(84 * sx), int(52 * sy)))
            else:
                # Forest mountain / canopy silhouettes
                pts = [
                    (int(x * sx), base_y),
                    (int((x + 28) * sx), int(48 * sy)),
                    (int((x + 56) * sx), int(64 * sy)),
                    (int((x + 80) * sx), base_y),
                ]
                pygame.draw.polygon(surf, stage.far_color, pts)
            x += 80.0

    def _draw_mid_layer(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        offset: float,
        sx: float,
        sy: float,
        mode: str,
        reduced_motion: bool,
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        x = -offset
        idx = 0
        while x < settings.INTERNAL_WIDTH + 96:
            cx = int((x + 24) * sx)
            if stage.id == "jungle":
                pygame.draw.rect(surf, (68, 46, 28), (cx - int(3 * sx), int(42 * sy), max(2, int(6 * sx)), base_y - int(42 * sy)))
                pygame.draw.circle(surf, stage.mid_color, (cx, int(44 * sy)), max(4, int(18 * sy)))
                pygame.draw.circle(surf, stage.near_color, (cx + int(10 * sx), int(50 * sy)), max(3, int(13 * sy)))
            elif stage.id == "plains":
                # Windmill
                if idx % 2 == 0:
                    pygame.draw.polygon(
                        surf,
                        (142, 104, 62),
                        [(cx - int(7 * sx), base_y), (cx - int(4 * sx), int(54 * sy)), (cx + int(4 * sx), int(54 * sy)), (cx + int(7 * sx), base_y)],
                    )
                    ang = 0.0 if reduced_motion else self.anim_time * 1.4
                    for b in range(4):
                        a = ang + b * (math.pi / 2)
                        bx = cx + int(math.cos(a) * 16 * sx)
                        by = int(56 * sy) + int(math.sin(a) * 16 * sy)
                        pygame.draw.line(surf, (238, 224, 186), (cx, int(56 * sy)), (bx, by), max(1, int(2 * sx)))
                else:
                    pygame.draw.rect(surf, stage.mid_color, (int(x * sx), int(84 * sy), int(78 * sx), int(24 * sy)))
            elif stage.id == "cherry":
                pygame.draw.rect(surf, (88, 52, 62), (cx - int(3 * sx), int(52 * sy), max(2, int(6 * sx)), base_y - int(52 * sy)))
                pygame.draw.circle(surf, stage.mid_color, (cx, int(50 * sy)), max(4, int(19 * sy)))
                pygame.draw.circle(surf, stage.accent_color, (cx - int(8 * sx), int(46 * sy)), max(3, int(12 * sy)))
            elif stage.id == "swamp":
                # Twisted swamp trees + hanging moss + croc silhouette in far puddle
                pygame.draw.rect(surf, stage.near_color, (cx - int(4 * sx), int(38 * sy), max(2, int(7 * sx)), base_y - int(38 * sy)))
                pygame.draw.line(surf, stage.accent_color, (cx - int(8 * sx), int(48 * sy)), (cx - int(8 * sx), int(74 * sy)), max(1, int(sx)))
                if idx % 2 == 1:
                    # Crocodile eyes silhouette
                    ey = int(98 * sy)
                    pygame.draw.ellipse(surf, (20, 32, 24), (cx + int(10 * sx), ey, int(22 * sx), int(6 * sy)))
                    pygame.draw.rect(surf, (224, 214, 72), (cx + int(22 * sx), ey, max(1, int(2 * sx)), max(1, int(2 * sy))))
            elif stage.id == "village":
                # Market stall with striped awning
                pygame.draw.rect(surf, (108, 74, 48), (cx - int(18 * sx), int(76 * sy), int(36 * sx), base_y - int(76 * sy)))
                pygame.draw.rect(surf, (186, 68, 54), (cx - int(22 * sx), int(68 * sy), int(44 * sx), int(10 * sy)))
                pygame.draw.rect(surf, stage.accent_color, (cx - int(12 * sx), int(68 * sy), int(8 * sx), int(10 * sy)))
                pygame.draw.rect(surf, stage.accent_color, (cx + int(6 * sx), int(68 * sy), int(8 * sx), int(10 * sy)))
                pygame.draw.rect(surf, (248, 218, 128), (cx - int(4 * sx), int(82 * sy), int(8 * sx), int(9 * sy)))
            else:  # midnight
                pts = [
                    (cx - int(16 * sx), base_y),
                    (cx, int(36 * sy)),
                    (cx + int(16 * sx), base_y),
                ]
                pygame.draw.polygon(surf, stage.mid_color, pts)
                pygame.draw.polygon(
                    surf,
                    stage.near_color,
                    [(cx - int(10 * sx), base_y), (cx + int(8 * sx), int(50 * sy)), (cx + int(22 * sx), base_y)],
                )
            x += 96.0
            idx += 1

    def _draw_near_layer(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        offset: float,
        sx: float,
        sy: float,
        mode: str,
        reduced_motion: bool,
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        x = -offset
        idx = 0
        while x < settings.INTERNAL_WIDTH + 64:
            px = int(x * sx)
            if stage.id == "jungle":
                # Hanging vines & flying birds/butterflies
                pygame.draw.line(surf, stage.near_color, (px + int(12 * sx), 0), (px + int(12 * sx), int(34 * sy)), max(1, int(sx)))
                if not reduced_motion and idx % 2 == 0:
                    bx = px + int((self.anim_time * 18) % 64 * sx)
                    by = int((26 + math.sin(self.anim_time * 5 + idx) * 6) * sy)
                    pygame.draw.line(surf, (250, 240, 180), (bx - int(3 * sx), by), (bx, by + int(2 * sy)), max(1, int(sx)))
                    pygame.draw.line(surf, (250, 240, 180), (bx, by + int(2 * sy)), (bx + int(3 * sx), by), max(1, int(sx)))
            elif stage.id == "plains":
                # Moving wooden background cart silhouettes & wheat tufts
                pygame.draw.line(surf, stage.accent_color, (px, base_y), (px - int(3 * sx), base_y - int(8 * sy)), max(1, int(sx)))
                pygame.draw.line(surf, stage.accent_color, (px + int(6 * sx), base_y), (px + int(8 * sx), base_y - int(10 * sy)), max(1, int(sx)))
                if idx % 3 == 0:
                    pygame.draw.rect(surf, stage.near_color, (px + int(16 * sx), base_y - int(10 * sy), int(18 * sx), int(8 * sy)))
            elif stage.id == "cherry":
                # Low decorative bridge railing posts
                pygame.draw.rect(surf, (132, 68, 78), (px, base_y - int(11 * sy), max(1, int(4 * sx)), int(11 * sy)))
                pygame.draw.line(surf, (164, 88, 98), (px, base_y - int(9 * sy)), (px + int(64 * sx), base_y - int(9 * sy)), max(1, int(2 * sy)))
            elif stage.id == "village":
                # Rustic fence along track edge
                pygame.draw.rect(surf, (92, 66, 46), (px, base_y - int(10 * sy), max(1, int(3 * sx)), int(10 * sy)))
                pygame.draw.line(surf, (124, 92, 66), (px, base_y - int(6 * sy)), (px + int(64 * sx), base_y - int(6 * sy)), max(1, int(sx)))
            else:
                pygame.draw.circle(surf, stage.near_color, (px + int(16 * sx), base_y), max(2, int(8 * sy)))
            x += 64.0
            idx += 1

    def clear_cache(self) -> None:
        self._sky_cache.clear()


def _lerp_color(
    c0: Tuple[int, int, int], c1: Tuple[int, int, int], t: float
) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c0[0] + (c1[0] - c0[0]) * t),
        int(c0[1] + (c1[1] - c0[1]) * t),
        int(c0[2] + (c1[2] - c0[2]) * t),
    )
