"""Optimized, richly detailed living parallax environments for 14 Minecraft-inspired biomes."""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings
from dora.sprites.loader import SpriteLoader
from dora.stages import StageDef

# Biome wind palette: (main_rgb, highlight_rgb, speed_mult, count, waviness)
_WIND_STYLES: Dict[str, Tuple[Tuple[int, int, int], Tuple[int, int, int], float, int, float]] = {
    "jungle": ((214, 248, 206), (242, 255, 224), 1.0, 5, 5.5),
    "plains": ((255, 248, 212), (255, 255, 238), 1.15, 6, 4.5),
    "cherry": ((255, 218, 234), (255, 242, 248), 1.05, 6, 6.2),
    "desert": ((250, 224, 158), (255, 244, 204), 1.35, 6, 3.8),
    "swamp": ((156, 206, 168), (198, 232, 198), 0.72, 5, 6.8),
    "taiga": ((230, 244, 255), (255, 255, 255), 1.45, 7, 3.4),
    "badlands": ((248, 194, 128), (255, 228, 178), 1.25, 5, 4.0),
    "savanna": ((255, 216, 148), (255, 240, 198), 1.15, 5, 4.6),
    "village": ((248, 224, 184), (255, 242, 212), 0.85, 4, 4.8),
    "nether": ((255, 168, 86), (255, 228, 132), 1.1, 5, 6.5),
    "lush_caves": ((168, 248, 198), (244, 248, 188), 0.65, 4, 6.0),
    "midnight": ((176, 206, 248), (218, 234, 255), 0.82, 5, 5.2),
    "ice_spikes": ((196, 246, 255), (242, 255, 255), 1.55, 7, 3.2),
    "the_end": ((214, 138, 255), (246, 206, 255), 0.9, 5, 7.0),
}

_SUN_BEAM_BIOMES = {
    "jungle": (212, 252, 188, 26),
    "plains": (255, 242, 178, 28),
    "cherry": (255, 220, 234, 26),
    "desert": (255, 238, 164, 30),
    "savanna": (255, 194, 118, 30),
    "badlands": (255, 188, 122, 24),
    "village": (255, 208, 148, 22),
    "lush_caves": (184, 252, 192, 20),
    "midnight": (198, 220, 255, 18),
}

_BIRD_BIOMES = {"jungle", "plains", "cherry", "savanna", "badlands", "village", "desert"}


class BackgroundRenderer:
    """Renders cached skies, living weather, flowing winds, 4 parallax layers, and a crisp 2-lane road."""

    def __init__(self, loader: Optional[SpriteLoader] = None) -> None:
        self.loader = loader
        self.scroll_x: float = 0.0
        self.anim_time: float = 0.0
        self._last_speed: float = 120.0
        self._sky_cache: Dict[Tuple[str, int, int, str], pygame.Surface] = {}
        self._fog_cache: Dict[Tuple[int, int, str, Tuple[int, int, int]], pygame.Surface] = {}
        self._beam_cache: Dict[Tuple[str, int, int], pygame.Surface] = {}
        self._halo_cache: Dict[Tuple[int, Tuple[int, int, int]], pygame.Surface] = {}
        self._fx_surf: Optional[pygame.Surface] = None
        self._fx_full_size: Tuple[int, int] = (0, 0)
        self._crossfade_surf: Optional[pygame.Surface] = None
        self.prev_stage: Optional[StageDef] = None
        self.crossfade_t: float = 1.0  # 1.0 = fully on current stage

    def reset(self) -> None:
        self.scroll_x = 0.0
        self._last_speed = 120.0
        self.prev_stage = None
        self.crossfade_t = 1.0

    def trigger_crossfade(self, from_stage: StageDef) -> None:
        self.prev_stage = from_stage
        self.crossfade_t = 0.0

    def update(self, dt: float, scroll_speed: float) -> None:
        self.scroll_x += scroll_speed * dt
        self.anim_time += dt
        self._last_speed = scroll_speed
        if self.crossfade_t < 1.0:
            blend_dur = max(0.1, settings.BIOME_BLEND_DURATION)
            self.crossfade_t = min(1.0, self.crossfade_t + dt / blend_dur)
            if self.crossfade_t >= 1.0:
                self.prev_stage = None

    def _get_fx_surf(self, size: Tuple[int, int]) -> Tuple[pygame.Surface, float, float]:
        """Native-resolution cached overlay buffer (avoids costly software scale passes)."""
        fw, fh = size
        if self._fx_surf is None or self._fx_surf.get_size() != (fw, fh):
            self._fx_surf = pygame.Surface((fw, fh), pygame.SRCALPHA)
        self._fx_surf.fill((0, 0, 0, 0))
        self._fx_full_size = (fw, fh)
        return self._fx_surf, fw / settings.INTERNAL_WIDTH, fh / settings.INTERNAL_HEIGHT

    def _blit_fx(self, target: pygame.Surface, fx: pygame.Surface) -> None:
        target.blit(fx, (0, 0))

    def _get_sky(self, stage: StageDef, w: int, h: int, mode: str) -> pygame.Surface:
        key = (stage.id, w, h, mode)
        cached = self._sky_cache.get(key)
        if cached is not None:
            return cached
        surf = pygame.Surface((w, h))
        horizon = int(h * (settings.PATH_TOP_Y / settings.INTERNAL_HEIGHT))
        if mode == "retro8":
            surf.fill(stage.retro_sky)
            pygame.draw.rect(surf, stage.far_color, (0, max(0, horizon - 18), w, 18))
        elif mode == "classic16":
            bands = 10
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

        sx = w / settings.INTERNAL_WIDTH
        sy = h / settings.INTERNAL_HEIGHT

        # Pre-bake sun/moon/cavern ceiling onto cached sky (zero per-frame alloc!)
        if stage.id == "midnight":
            mx, my = int(252 * sx), int(28 * sy)
            rad = max(4, int(14 * sy))
            if mode == "modern":
                glow = pygame.Surface((rad * 7, rad * 7), pygame.SRCALPHA)
                # Ominous outer blood-violet moon ring
                pygame.draw.circle(glow, (142, 74, 118, 24), (rad * 3 + rad // 2, rad * 3 + rad // 2), rad * 3 + rad // 3)
                pygame.draw.circle(glow, (186, 206, 255, 28), (rad * 3 + rad // 2, rad * 3 + rad // 2), rad * 3)
                pygame.draw.circle(glow, (224, 232, 255, 58), (rad * 3 + rad // 2, rad * 3 + rad // 2), rad * 2)
                surf.blit(glow, (mx - rad * 3 - rad // 2, my - rad * 3 - rad // 2))
            pygame.draw.circle(surf, (236, 238, 218), (mx, my), rad)
            pygame.draw.circle(surf, (184, 188, 176), (mx - max(1, int(3 * sx)), my - max(1, int(2 * sy))), max(1, int(3 * sy)))
            pygame.draw.circle(surf, (172, 178, 168), (mx + max(1, int(4 * sx)), my + max(1, int(3 * sy))), max(1, int(2 * sy)))
        elif stage.id in ("plains", "jungle", "cherry", "desert", "savanna", "badlands", "village"):
            sun_colors = {
                "cherry": (255, 222, 232),
                "desert": (255, 246, 188),
                "savanna": (255, 198, 112),
                "badlands": (255, 184, 108),
                "village": (255, 204, 138),
            }
            sun_col = sun_colors.get(stage.id, (255, 242, 168))
            sx_pos, sy_pos = int(262 * sx), int((26 if stage.id != "savanna" else 44) * sy)
            rad = max(4, int((13 if stage.id in ("desert", "savanna") else 11) * sy))
            if mode == "modern":
                glow = pygame.Surface((rad * 6, rad * 6), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*sun_col, 24), (rad * 3, rad * 3), rad * 3)
                pygame.draw.circle(glow, (*sun_col, 52), (rad * 3, rad * 3), rad * 2)
                surf.blit(glow, (sx_pos - rad * 3, sy_pos - rad * 3))
            pygame.draw.circle(surf, sun_col, (sx_pos, sy_pos), rad)
            # Crisp inner highlight disk
            pygame.draw.circle(surf, _lerp_color(sun_col, (255, 255, 255), 0.55), (sx_pos - max(1, rad // 5), sy_pos - max(1, rad // 5)), max(2, int(rad * 0.58)))
        elif stage.id == "lush_caves":
            pygame.draw.rect(surf, (22, 30, 26), (0, 0, w, max(6, int(18 * sy))))
            for i in range(10):
                rx = int((i * 36) * sx)
                pygame.draw.ellipse(surf, (58, 112, 62), (rx, int(10 * sy), int(46 * sx), int(12 * sy)))
        elif stage.id == "nether":
            pygame.draw.rect(surf, (38, 12, 18), (0, 0, w, max(6, int(14 * sy))))
            for i in range(8):
                cx = int((i * 44) * sx)
                pygame.draw.polygon(
                    surf, (56, 18, 22),
                    [(cx, 0), (cx + int(48 * sx), 0), (cx + int(24 * sx), int(24 * sy))],
                )
        elif stage.id == "the_end":
            if mode == "modern":
                neb = pygame.Surface((w, horizon), pygame.SRCALPHA)
                pygame.draw.ellipse(neb, (148, 52, 198, 42), (int(60 * sx), int(8 * sy), int(200 * sx), int(56 * sy)))
                pygame.draw.ellipse(neb, (218, 112, 248, 26), (int(96 * sx), int(18 * sy), int(128 * sx), int(34 * sy)))
                surf.blit(neb, (0, 0))

        path_top = int(settings.PATH_TOP_Y * sy)
        ground_col = stage.retro_ground if mode == "retro8" else stage.ground_color
        pygame.draw.rect(surf, ground_col, (0, path_top, w, h - path_top))
        self._sky_cache[key] = surf
        return surf

    def _get_sunbeams(self, stage: StageDef, w: int, h: int) -> Optional[pygame.Surface]:
        spec = _SUN_BEAM_BIOMES.get(stage.id)
        if spec is None:
            return None
        key = (stage.id, w, h)
        cached = self._beam_cache.get(key)
        if cached is not None:
            return cached
        sx = w / settings.INTERNAL_WIDTH
        sy = h / settings.INTERNAL_HEIGHT
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        r, g, b, base_a = spec
        if stage.id == "lush_caves":
            origins = [(64, 14, 18, 34), (168, 14, 24, 42), (256, 14, 16, 30)]
            for ox, oy, top_w, bot_w in origins:
                pts = [
                    (int((ox - top_w * 0.5) * sx), int(oy * sy)),
                    (int((ox + top_w * 0.5) * sx), int(oy * sy)),
                    (int((ox - 28 + bot_w * 0.5) * sx), int(settings.PATH_TOP_Y * sy)),
                    (int((ox - 28 - bot_w * 0.5) * sx), int(settings.PATH_TOP_Y * sy)),
                ]
                pygame.draw.polygon(surf, (r, g, b, base_a), pts)
        else:
            sun_x = 252 if stage.id == "midnight" else 262
            sun_y = 44 if stage.id == "savanna" else 26
            spreads = [(-175, -125), (-118, -74), (-58, -22)]
            for dx0, dx1 in spreads:
                pts = [
                    (int((sun_x - 8) * sx), int(sun_y * sy)),
                    (int((sun_x + 8) * sx), int(sun_y * sy)),
                    (int((sun_x + dx1) * sx), int((settings.PATH_TOP_Y + 4) * sy)),
                    (int((sun_x + dx0) * sx), int((settings.PATH_TOP_Y + 4) * sy)),
                ]
                pygame.draw.polygon(surf, (r, g, b, base_a), pts)
        self._beam_cache[key] = surf
        return surf

    def _get_fog_strip(self, w: int, h: int, mode: str, color: Tuple[int, int, int]) -> pygame.Surface:
        key = (w, h, mode, color)
        cached = self._fog_cache.get(key)
        if cached is not None:
            return cached
        fog = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(h):
            t = y / max(1, h - 1)
            wave = math.sin(t * math.pi)
            peak_a = 52 if mode == "modern" else 30
            pygame.draw.line(fog, (*color, int(peak_a * wave)), (0, y), (w, y))
        self._fog_cache[key] = fog
        return fog

    def draw(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        mode: str = "retro8",
        low_end: bool = False,
        reduced_motion: bool = False,
        boost_active: bool = False,
    ) -> None:
        if self.prev_stage is not None and self.crossfade_t < 1.0:
            self._draw_single(surf, self.prev_stage, mode, low_end, reduced_motion, boost_active)
            size = surf.get_size()
            if self._crossfade_surf is None or self._crossfade_surf.get_size() != size:
                self._crossfade_surf = pygame.Surface(size)
            overlay = self._crossfade_surf
            self._draw_single(overlay, stage, mode, low_end, reduced_motion, boost_active)
            t = max(0.0, min(1.0, self.crossfade_t))
            eased = t * t * (3.0 - 2.0 * t)
            overlay.set_alpha(int(255 * eased))
            surf.blit(overlay, (0, 0))
            return
        self._draw_single(surf, stage, mode, low_end, reduced_motion, boost_active)

    def _draw_single(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        mode: str,
        low_end: bool,
        reduced_motion: bool,
        boost_active: bool,
    ) -> None:
        w, h = surf.get_size()
        sx = w / settings.INTERNAL_WIDTH
        sy = h / settings.INTERNAL_HEIGHT

        override = self.loader.load_image(f"backgrounds/{stage.id}/sky.png") if self.loader else None
        if override is not None:
            surf.blit(pygame.transform.scale(override, (w, h)), (0, 0))
        else:
            surf.blit(self._get_sky(stage, w, h, mode), (0, 0))

        # Diagonal breathing sunbeams / cave shafts (modern, non-low-end)
        if mode == "modern" and not low_end:
            beams = self._get_sunbeams(stage, w, h)
            if beams is not None:
                pulse = 1.0 if reduced_motion else (0.78 + 0.22 * math.sin(self.anim_time * 0.9))
                beams.set_alpha(int(255 * pulse))
                surf.blit(beams, (0, 0))

        # Stars / Aurora / Clouds
        if stage.id in ("midnight", "the_end"):
            star_col = (224, 152, 255) if stage.id == "the_end" else (240, 244, 255)
            for i in range(28):
                tx = int(((i * 53 + 17) % 320) * sx)
                ty = int(((i * 29 + 7) % 68) * sy)
                if not reduced_motion:
                    f = 0.62 + 0.38 * math.sin(self.anim_time * (2.0 + (i % 4) * 0.6) + i)
                    col = (int(star_col[0] * f), int(star_col[1] * f), int(star_col[2] * f))
                else:
                    col = star_col
                sz = max(1, int(sx * (1.4 if i % 6 == 0 else 1.0)))
                pygame.draw.rect(surf, col, (tx, ty, sz, sz))
                if mode == "modern" and i % 7 == 0 and not low_end:
                    # Delicate 4-point star glint
                    pygame.draw.line(surf, col, (tx - sz, ty + sz // 2), (tx + sz * 2, ty + sz // 2), 1)
                    pygame.draw.line(surf, col, (tx + sz // 2, ty - sz), (tx + sz // 2, ty + sz * 2), 1)
        elif stage.id == "ice_spikes" and not low_end:
            self._draw_aurora(surf, sx, sy, mode, reduced_motion)
        elif stage.id not in ("nether", "lush_caves") and not low_end:
            self._draw_clouds(surf, stage, sx, sy, mode, reduced_motion)

        # Distant ambient wildlife / flocking birds / drifting wisps
        if not low_end and not reduced_motion:
            self._draw_ambient_sky_life(surf, stage, sx, sy, mode)

        # Flowing background wind ribbons (behind mid layer for airy depth)
        if not low_end and not reduced_motion:
            self._draw_wind_ribbons(surf, stage, sx, sy, mode, layer="far", boost_active=boost_active)

        # Layer 1: Far parallax (0.15x)
        far_off = (self.scroll_x * 0.15) % 80.0
        self._draw_far_layer(surf, stage, far_off, sx, sy, mode, reduced_motion)

        # Layer 2: Mid parallax (0.35x)
        mid_off = (self.scroll_x * 0.35) % 96.0
        self._draw_mid_layer(surf, stage, mid_off, sx, sy, mode, reduced_motion)

        # Layer 3: Near parallax decorations (0.65x)
        if not low_end:
            near_off = (self.scroll_x * 0.65) % 64.0
            self._draw_near_layer(surf, stage, near_off, sx, sy, mode, reduced_motion)

        # Crisp 2-lane running road with shoulder curbs, center divider & verge details
        self._draw_two_lane_road(surf, stage, w, h, sx, sy, mode, low_end, reduced_motion)

        # Midground flowing wind gusts sweeping across the horizon & lane edges
        if not low_end and not reduced_motion:
            self._draw_wind_ribbons(surf, stage, sx, sy, mode, layer="mid", boost_active=boost_active)

        # Atmospheric drifting mist/glow strips & scary biome accents
        if not low_end:
            t_sway = 0.0 if reduced_motion else self.anim_time
            if stage.id == "swamp":
                fog_h = max(6, int(32 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (108, 168, 128))
                drift_y = int(math.sin(t_sway * 0.8) * 3 * sy)
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 18) * sy) + drift_y))
                # Rising bog bubbles in background marsh
                for b in range(4):
                    bx = int(((b * 88 + 30 - self.scroll_x * 0.45) % 340 - 10) * sx)
                    phase = (t_sway * 0.9 + b * 0.7) % 2.4
                    if phase < 1.0:
                        rad = max(1, int((1.0 + phase * 2.4) * sy))
                        by = int((settings.PATH_TOP_Y - 3 - phase * 2.0) * sy)
                        pygame.draw.circle(surf, (152, 224, 152), (bx, by), rad, 1)
                # Eerie blinking eyes peering from swamp shadows
                self._draw_lurking_eyes(surf, sx, sy, t_sway, (198, 248, 72), count=3, y_base=98)
            elif stage.id == "nether":
                fog_h = max(6, int(26 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (244, 88, 32))
                pulse_y = int(math.sin(t_sway * 1.9) * 2.5 * sy)
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 16) * sy) + pulse_y))
                # Subtle ominous ember cracks glowing along the horizon floor
                crack_off = (self.scroll_x * 0.5) % 90.0
                cx = -crack_off
                while cx < settings.INTERNAL_WIDTH + 90:
                    px = int(cx * sx)
                    py = int((settings.PATH_TOP_Y + 1) * sy)
                    glow_p = 0.65 + 0.35 * math.sin(t_sway * 3.2 + cx * 0.05)
                    cc = (int(255 * glow_p), int(112 * glow_p), int(28 * glow_p))
                    pygame.draw.line(surf, cc, (px, py), (px + int(12 * sx), py + max(1, int(2 * sy))), max(1, int(1.2 * sy)))
                    pygame.draw.line(surf, cc, (px + int(12 * sx), py + max(1, int(2 * sy))), (px + int(22 * sx), py), max(1, int(sy)))
                    cx += 90.0
            elif stage.id == "taiga" or stage.id == "ice_spikes":
                fog_h = max(5, int(20 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (214, 240, 255))
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 12) * sy)))
            elif stage.id == "lush_caves":
                fog_h = max(5, int(22 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (92, 188, 138))
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 13) * sy)))
                self._draw_lurking_eyes(surf, sx, sy, t_sway, (124, 252, 208), count=2, y_base=96)
            elif stage.id == "the_end":
                fog_h = max(5, int(24 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (118, 42, 168))
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 14) * sy)))
                self._draw_lurking_eyes(surf, sx, sy, t_sway, (238, 108, 255), count=3, y_base=94)
            elif stage.id == "midnight":
                # Creeping low graveyard mist + haunting peeking crimson eyes
                fog_h = max(6, int(28 * sy))
                fog = self._get_fog_strip(w, fog_h, mode, (96, 118, 168))
                surf.blit(fog, (0, int((settings.PATH_TOP_Y - 18) * sy) + int(math.sin(t_sway * 0.6) * 2 * sy)))
                self._draw_lurking_eyes(surf, sx, sy, t_sway, (255, 76, 68), count=3, y_base=96)
                mx = -(self.scroll_x * 0.85) % 72.0
                idx = 0
                while mx < settings.INTERNAL_WIDTH + 16:
                    px, py = int(mx * sx), int((settings.PATH_TOP_Y + 2) * sy)
                    pygame.draw.rect(surf, (198, 206, 198), (px, py - int(3 * sy), max(1, int(2 * sx)), max(2, int(4 * sy))))
                    glow_r = max(2, int((3.0 + 0.8 * math.sin(t_sway * 3.0 + idx)) * sx))
                    pygame.draw.circle(surf, (124, 248, 196), (px + int(sx), py - int(4 * sy)), glow_r)
                    mx += 72.0
                    idx += 1

    def draw_foreground(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        mode: str = "retro8",
        low_end: bool = False,
        reduced_motion: bool = False,
        boost_active: bool = False,
    ) -> None:
        """Draw crisp low-edge parallax grass/scenery and Turbo Boost speed lines.

        Always stays strictly below the lower lane margin (y >= 172) or along the far
        screen edges so obstacles, coins, Dora, and the Fox remain 100% readable.
        """
        if low_end:
            return
        w, h = surf.get_size()
        sx = w / settings.INTERNAL_WIDTH
        sy = h / settings.INTERNAL_HEIGHT
        t = 0.0 if reduced_motion else self.anim_time
        fg_off = (self.scroll_x * 1.28) % 52.0
        base_y = h - max(1, int(1.0 * sy))
        sway_base = 0.0 if reduced_motion else math.sin(t * 3.8) * 2.5

        x = -fg_off
        idx = 0
        dark_col = _lerp_color(stage.near_color, (12, 14, 18), 0.32)
        hi_col = _lerp_color(stage.accent_color, stage.mid_color, 0.35)
        while x < settings.INTERNAL_WIDTH + 52:
            px = int(x * sx)
            sway = (sway_base + (0.0 if reduced_motion else math.sin(t * 4.5 + idx * 1.7) * 1.8)) * sx
            if stage.id in ("jungle", "plains", "cherry", "savanna", "swamp", "lush_caves"):
                blade_h = (6.5 + (idx % 3) * 2.0) * sy
                tip_col = (255, 206, 224) if stage.id == "cherry" and idx % 3 == 0 else hi_col
                for b in (-4, 0, 5):
                    bx = px + int(b * sx)
                    bh = blade_h * (0.78 if b != 0 else 1.0)
                    pygame.draw.line(surf, dark_col, (bx, base_y), (int(bx - sway - b * 0.4 * sx), int(base_y - bh)), max(1, int(1.4 * sx)))
                    pygame.draw.line(surf, tip_col, (bx, base_y), (int(bx - sway * 0.85 - b * 0.25 * sx), int(base_y - bh * 0.88)), max(1, int(0.9 * sx)))
            elif stage.id in ("taiga", "ice_spikes"):
                drift_w = int((18 + (idx % 2) * 8) * sx)
                drift_h = max(3, int((4.5 + (idx % 2) * 1.8) * sy))
                pygame.draw.ellipse(surf, (232, 246, 255), (px, base_y - drift_h, drift_w, drift_h * 2))
            elif stage.id in ("desert", "badlands"):
                pygame.draw.ellipse(surf, dark_col, (px, base_y - int(3.5 * sy), int(14 * sx), int(6 * sy)))
                if idx % 2 == 0:
                    pygame.draw.line(surf, hi_col, (px + int(4 * sx), base_y), (int(px + 2 * sx - sway), base_y - int(6 * sy)), max(1, int(sx)))
            elif stage.id == "nether":
                glow = (252, 134, 42) if (idx % 2 == 0) else (196, 48, 36)
                pygame.draw.rect(surf, glow, (px, base_y - max(2, int(2.6 * sy)), max(4, int(10 * sx)), max(2, int(3 * sy))))
            elif stage.id == "the_end":
                pygame.draw.rect(surf, (28, 16, 44), (px, base_y - max(2, int(3.5 * sy)), max(5, int(14 * sx)), max(2, int(4 * sy))))
                if idx % 3 == 0:
                    pygame.draw.circle(surf, (224, 118, 255), (px + int(6 * sx), base_y - int(4 * sy)), max(1, int(1.6 * sy)))
            else:  # village, midnight
                pygame.draw.ellipse(surf, dark_col, (px, base_y - int(4 * sy), int(16 * sx), int(7 * sy)))
                if stage.id == "midnight" and idx % 2 == 1:
                    pulse = 0.65 + 0.35 * math.sin(t * 3.4 + idx)
                    gc = (int(128 * pulse), int(250 * pulse), int(198 * pulse))
                    pygame.draw.circle(surf, gc, (px + int(8 * sx), base_y - int(4 * sy)), max(1, int(1.8 * sy)))
            x += 52.0
            idx += 1

        # High-speed wind lines during Turbo Boost (direct draw — zero 8MB RGBA blit!)
        if boost_active and not reduced_motion:
            for i in range(10):
                ly = int(((i * 19 + 8) % 166) * sy)
                if 98 * sy < ly < 168 * sy and i % 3 != 0:
                    continue  # keep center lanes clean
                speed = 460.0 + (i % 4) * 90.0
                lx = int(((w + 160) - (t * speed + i * 137) % (w + 220)))
                ln = int((34 + (i % 3) * 18) * sx)
                col = _lerp_color(stage.sky_bottom, (255, 240, 148), 0.65) if i % 2 == 0 else _lerp_color(stage.sky_bottom, (168, 248, 255), 0.65)
                pygame.draw.line(surf, col, (lx, ly), (lx + ln, ly), max(1, int(1.4 * sy)))

        # Eerie slanted rain + occasional distant lightning flash in Dark Swamp
        if stage.id == "swamp" and not reduced_motion:
            cycle = t % 7.5
            if 0.0 < cycle < 0.14 or 0.22 < cycle < 0.30:
                fx, fsx, fsy = self._get_fx_surf((w, h))
                flash_a = 64 if mode == "modern" else 38
                fx.fill((204, 224, 255, flash_a))
                bx = int((76 + int(t // 7.5) * 67 % 170) * fsx)
                pts = [
                    (bx, 0),
                    (bx - int(8 * fsx), int(22 * fsy)),
                    (bx + int(6 * fsx), int(38 * fsy)),
                    (bx - int(10 * fsx), int(68 * fsy)),
                ]
                pygame.draw.lines(fx, (236, 248, 255, 190), False, pts, max(1, int(2 * fsx)))
                self._blit_fx(surf, fx)
            rain_col = _lerp_color(stage.sky_bottom, (206, 232, 238), 0.58 if mode == "modern" else 0.45)
            for i in range(28):
                rx = int(((i * 37 + 19 - t * 145) % 340 - 10) * sx)
                ry = int(((i * 23 + t * 230) % 192 - 12) * sy)
                pygame.draw.line(surf, rain_col, (rx, ry), (rx - int(4 * sx), ry + int(9 * sy)), max(1, int(0.8 * sx)))

    def _draw_lurking_eyes(
        self,
        surf: pygame.Surface,
        sx: float,
        sy: float,
        t: float,
        color: Tuple[int, int, int],
        count: int = 3,
        y_base: int = 96,
    ) -> None:
        """Draw creepy slowly blinking pairs of eyes peering from dark backgrounds."""
        for i in range(count):
            # Periodic blink cycle so eyes appear, glare eerily, then blink shut
            phase = (t * 0.55 + i * 1.9) % 4.2
            if phase > 3.55:
                continue
            ex = int(((i * 112 + 42 - self.scroll_x * 0.35) % 340 - 10) * sx)
            ey = int((y_base - (i % 2) * 14) * sy)
            sep = max(3, int(4.5 * sx))
            rad = max(1, int(1.6 * sy))
            pygame.draw.circle(surf, color, (ex, ey), rad)
            pygame.draw.circle(surf, color, (ex + sep, ey), rad)

    def _draw_aurora(self, surf: pygame.Surface, sx: float, sy: float, mode: str, reduced_motion: bool) -> None:
        t = 0.0 if reduced_motion else self.anim_time * 1.4
        pts = []
        for i in range(0, 321, 16):
            y = 24 + math.sin(i * 0.03 + t) * 8 + math.sin(i * 0.07 - t * 0.6) * 2.5
            pts.append((int(i * sx), int(y * sy)))
        col = (98, 248, 214) if mode != "retro8" else (112, 232, 218)
        if mode == "modern":
            fx, fsx, fsy = self._get_fx_surf(surf.get_size())
            for j in range(0, 320, 16):
                y0 = 24 + math.sin(j * 0.03 + t) * 8 + math.sin(j * 0.07 - t * 0.6) * 2.5
                y1 = 24 + math.sin((j + 16) * 0.03 + t) * 8 + math.sin((j + 16) * 0.07 - t * 0.6) * 2.5
                x0, x1 = int(j * fsx), int((j + 16) * fsx)
                yy0, yy1 = int(y0 * fsy), int(y1 * fsy)
                drop = int((18 + 8 * math.sin(t + j * 0.04)) * fsy)
                poly = [(x0, yy0 - int(6 * fsy)), (x1, yy1 - int(6 * fsy)), (x1, yy1 + drop), (x0, yy0 + drop)]
                pygame.draw.polygon(fx, (92, 248, 212, 34), poly)
                pygame.draw.polygon(fx, (148, 178, 255, 24), [(x0, yy0), (x1, yy1), (x1, yy1 + int(drop * 1.35)), (x0, yy0 + int(drop * 1.35))])
            self._blit_fx(surf, fx)
        pygame.draw.lines(surf, col, False, pts, max(2, int(3.2 * sy)))
        pts2 = [(px, py + max(2, int(5 * sy))) for px, py in pts]
        pygame.draw.lines(surf, (148, 178, 252), False, pts2, max(1, int(2.0 * sy)))

    def _draw_clouds(
        self, surf: pygame.Surface, stage: StageDef, sx: float, sy: float, mode: str, reduced_motion: bool
    ) -> None:
        cloud_map = {
            "swamp": (96, 118, 108),
            "cherry": (255, 232, 240),
            "village": (238, 198, 172),
            "desert": (255, 244, 214),
            "badlands": (244, 196, 152),
            "savanna": (252, 208, 162),
            "taiga": (234, 244, 254),
        }
        cloud_col = cloud_map.get(stage.id, (248, 246, 242))
        shade_col = _lerp_color(cloud_col, stage.sky_top, 0.28)
        drift = 0.0 if reduced_motion else self.anim_time * 7.5
        for i in range(5):
            layer_depth = 0.55 if i % 2 == 0 else 1.0
            cx = int(((i * 84 + 14 - drift * layer_depth) % 410 - 50) * sx)
            cy = int((14 + (i % 3) * 11) * sy)
            cw = max(16, int((26 + (i % 3) * 9) * sx * (0.85 if layer_depth < 1 else 1.05)))
            ch = max(5, int(8.5 * sy))
            pygame.draw.ellipse(surf, shade_col, (cx, cy + max(1, int(1.8 * sy)), cw, ch))
            pygame.draw.ellipse(surf, cloud_col, (cx + max(1, int(2 * sx)), cy, cw - max(2, int(4 * sx)), ch))
            if mode == "modern":
                pygame.draw.circle(surf, cloud_col, (cx + cw // 2, cy), max(3, int(5.5 * sy)))
                pygame.draw.circle(surf, cloud_col, (cx + cw // 3, cy + max(1, int(1.5 * sy))), max(2, int(4.0 * sy)))

    def _draw_ambient_sky_life(
        self, surf: pygame.Surface, stage: StageDef, sx: float, sy: float, mode: str
    ) -> None:
        t = self.anim_time
        if stage.id in _BIRD_BIOMES:
            bird_col = _lerp_color(stage.near_color, (26, 24, 34), 0.55)
            # Two small flocks gliding peacefully across the sky
            for flock in range(2):
                fx_base = ((360 - (t * (16 + flock * 7) + flock * 170)) % 390) - 35
                fy_base = 22 + flock * 16 + math.sin(t * 0.9 + flock * 2.0) * 4
                for b in range(3):
                    bx = (fx_base + b * 10 - (1 if b == 2 else 0) * 2) * sx
                    by = (fy_base + abs(b - 1) * 3.5) * sy
                    flap = math.sin(t * 7.5 + b * 1.1 + flock * 2.2) * 2.4 * sy
                    wing = 3.2 * sx
                    pygame.draw.line(surf, bird_col, (int(bx - wing), int(by - flap)), (int(bx), int(by + 0.8 * sy)), max(1, int(0.9 * sx)))
                    pygame.draw.line(surf, bird_col, (int(bx), int(by + 0.8 * sy)), (int(bx + wing), int(by - flap)), max(1, int(0.9 * sx)))
        elif stage.id in ("midnight", "lush_caves"):
            bat_col = (24, 20, 38) if stage.id == "midnight" else (46, 56, 48)
            for b in range(3):
                bx = ((350 - (t * (26 + b * 6) + b * 115)) % 370 - 25) * sx
                by = (26 + (b % 2) * 18 + math.sin(t * 2.4 + b * 1.9) * 5) * sy
                flap = math.sin(t * 11.0 + b) * 2.8 * sy
                wing = 4.0 * sx
                pygame.draw.line(surf, bat_col, (int(bx - wing), int(by - flap)), (int(bx), int(by)), max(1, int(1.1 * sx)))
                pygame.draw.line(surf, bat_col, (int(bx), int(by)), (int(bx + wing), int(by - flap)), max(1, int(1.1 * sx)))
        elif stage.id == "the_end":
            # Distant gliding Ender wisps
            for b in range(2):
                bx = ((350 - (t * (22 + b * 9) + b * 165)) % 370 - 25) * sx
                by = (24 + b * 16 + math.sin(t * 1.8 + b) * 6) * sy
                pygame.draw.ellipse(surf, (38, 18, 56), (int(bx - 5 * sx), int(by - 2 * sy), int(10 * sx), max(2, int(4 * sy))))
                pygame.draw.circle(surf, (238, 118, 255), (int(bx - 2 * sx), int(by)), max(1, int(1.2 * sx)))

    def _draw_wind_ribbons(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        sx: float,
        sy: float,
        mode: str,
        layer: str,
        boost_active: bool,
    ) -> None:
        main_col, hi_col, spd_mult, count, waviness = _WIND_STYLES.get(
            stage.id, ((242, 248, 255), (255, 255, 255), 1.0, 5, 4.5)
        )
        speed_factor = max(0.75, min(1.9, self._last_speed / 135.0)) * spd_mult * (1.5 if boost_active else 1.0)
        t = self.anim_time
        is_far = layer == "far"
        n = max(2, count - (2 if is_far else 2))
        y_min, y_max = (18.0, 74.0) if is_far else (68.0, 114.0)

        if mode == "modern":
            # Tapered blended ribbon lines drawn directly (zero full-screen RGBA clear+blit overhead!)
            bg_ref = stage.sky_top if is_far else stage.sky_bottom
            blend_peak = 0.38 if is_far else 0.56
            if boost_active:
                blend_peak = min(0.85, blend_peak + 0.22)
            for i in range(n):
                seed = i * 73.1 + (0.0 if is_far else 19.7)
                rib_speed = (62.0 + (i % 3) * 24.0) * speed_factor
                head_x = 390.0 - ((t * rib_speed + seed * 5.0) % 470.0)
                base_y = y_min + ((i + 0.5) / n) * (y_max - y_min) + math.sin(t * 0.7 + seed) * 4.5
                rib_len = (46.0 + (i % 3) * 18.0) * (0.9 if is_far else 1.15)
                steps = 9
                pts: List[Tuple[int, int]] = []
                for s in range(steps + 1):
                    frac = s / steps
                    px = head_x + frac * rib_len
                    curl = math.sin(frac * math.tau * 0.85 - t * 3.8 + seed) * waviness * (0.45 + 0.55 * frac)
                    pts.append((int(px * sx), int((base_y + curl) * sy)))
                for s in range(steps):
                    fade = math.sin((s + 0.5) / steps * math.pi)
                    base_c = hi_col if (s in (2, 3)) else main_col
                    col = _lerp_color(bg_ref, base_c, blend_peak * fade)
                    thick = max(1, int((1.3 if is_far else 1.9) * sy * (0.65 + 0.5 * fade)))
                    pygame.draw.line(surf, col, pts[s], pts[s + 1], thick)
        else:
            # Crisp pixel-art wind streaks for retro8 / classic16
            streak_col = _lerp_color(main_col, stage.sky_bottom, 0.25 if is_far else 0.05)
            for i in range(n):
                seed = i * 67.3 + (0.0 if is_far else 23.1)
                rib_speed = (68.0 + (i % 3) * 26.0) * speed_factor
                hx = 360.0 - ((t * rib_speed + seed * 5.0) % 420.0)
                by = y_min + ((i + 0.5) / n) * (y_max - y_min)
                ln = 24.0 + (i % 3) * 11.0
                segs = 5
                prev = None
                for s in range(segs + 1):
                    frac = s / segs
                    px = int((hx + frac * ln) * sx)
                    py = int((by + math.sin(frac * math.pi * 1.4 - t * 3.4 + seed) * (waviness * 0.45)) * sy)
                    if prev is not None:
                        pygame.draw.line(surf, streak_col, prev, (px, py), max(1, int(0.8 * sy)))
                    prev = (px, py)

    def _draw_two_lane_road(
        self,
        surf: pygame.Surface,
        stage: StageDef,
        w: int,
        h: int,
        sx: float,
        sy: float,
        mode: str,
        low_end: bool,
        reduced_motion: bool,
    ) -> None:
        path_top = int(settings.PATH_TOP_Y * sy)
        road_top = int(112 * sy)
        road_bottom = int(172 * sy)
        road_h = max(8, road_bottom - road_top)

        verge_col = stage.retro_ground if mode == "retro8" else stage.ground_color
        pygame.draw.rect(surf, verge_col, (0, path_top, w, h - path_top))

        road_col = _lerp_color(stage.ground_color, stage.lane_color, 0.58)
        road_edge = _lerp_color(stage.ground_color, (24, 20, 22), 0.34)
        pygame.draw.rect(surf, road_col, (0, road_top, w, road_h))

        pygame.draw.rect(surf, road_edge, (0, road_top - max(1, int(2 * sy)), w, max(2, int(2.6 * sy))))
        pygame.draw.rect(surf, road_edge, (0, road_bottom, w, max(2, int(2.8 * sy))))
        pygame.draw.line(surf, stage.accent_color, (0, path_top), (w, path_top), max(1, int(sy)))

        divider_y = int(((settings.LANE_Y[0] + settings.LANE_Y[1]) * 0.5 - 3) * sy)
        pygame.draw.line(surf, road_edge, (0, divider_y), (w, divider_y), max(1, int(sy)))

        dash_off = self.scroll_x % 36.0
        x = -dash_off
        while x < settings.INTERNAL_WIDTH:
            pygame.draw.rect(
                surf,
                stage.accent_color,
                (int(x * sx), divider_y - max(1, int(0.8 * sy)), max(6, int(18 * sx)), max(1, int(2.0 * sy))),
            )
            x += 36.0

        if not low_end:
            sway = 0.0 if reduced_motion else math.sin(self.anim_time * 4.2) * 1.8 * sx
            peb_off = self.scroll_x % 48.0
            px = -peb_off
            idx = 0
            flower_cols = {
                "plains": (255, 224, 88),
                "jungle": (255, 168, 198),
                "cherry": (255, 212, 228),
                "savanna": (248, 194, 96),
                "lush_caves": (248, 148, 222),
            }
            fcol = flower_cols.get(stage.id)
            while px < settings.INTERNAL_WIDTH + 48:
                ry0 = int((126 + (idx % 3) * 14) * sy)
                pygame.draw.rect(surf, road_edge, (int(px * sx), ry0, max(1, int(2 * sx)), max(1, int(1 * sy))))
                gx = int((px + 12) * sx)
                if stage.id not in ("nether", "the_end", "ice_spikes"):
                    blade_sway = sway * (0.7 if idx % 2 == 0 else 1.25)
                    pygame.draw.line(surf, stage.accent_color, (gx, road_top - 2), (int(gx - 2 * sx - blade_sway), road_top - max(3, int(5.5 * sy))), max(1, int(sx * 0.7)))
                    pygame.draw.line(surf, stage.accent_color, (gx, road_top - 2), (int(gx + 2 * sx - blade_sway), road_top - max(3, int(4.8 * sy))), max(1, int(sx * 0.7)))
                    if fcol is not None and idx % 2 == 0:
                        pygame.draw.circle(surf, fcol, (int(gx - blade_sway * 0.9), road_top - max(4, int(6 * sy))), max(1, int(1.3 * sy)))
                if idx % 2 == 0:
                    pygame.draw.circle(surf, stage.accent_color, (gx + max(2, int(14 * sx)), int((road_bottom + 4) * sy)), max(1, int(1.5 * sy)))
                px += 48.0
                idx += 1

    def _draw_far_layer(
        self, surf: pygame.Surface, stage: StageDef, offset: float, sx: float, sy: float, mode: str, reduced_motion: bool
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        t = 0.0 if reduced_motion else self.anim_time
        x = -offset
        idx = 0
        while x < settings.INTERNAL_WIDTH + 80:
            fx = int(x * sx)
            if stage.id == "desert":
                pygame.draw.polygon(
                    surf, (212, 174, 104),
                    [(fx, base_y), (fx + int(38 * sx), int(46 * sy)), (fx + int(76 * sx), base_y)],
                )
                pygame.draw.polygon(
                    surf, (176, 136, 76),
                    [(fx + int(38 * sx), int(46 * sy)), (fx + int(76 * sx), base_y), (fx + int(44 * sx), base_y)],
                )
            elif stage.id == "badlands":
                top_y = int((46 + (idx % 2) * 12) * sy)
                pygame.draw.rect(surf, (182, 88, 54), (fx, top_y, int(72 * sx), base_y - top_y))
                pygame.draw.rect(surf, (226, 152, 82), (fx, top_y + int(10 * sy), int(72 * sx), max(2, int(8 * sy))))
                pygame.draw.rect(surf, (238, 198, 126), (fx, top_y + int(24 * sy), int(72 * sx), max(2, int(6 * sy))))
            elif stage.id == "plains":
                pygame.draw.ellipse(surf, stage.far_color, (fx, int(58 * sy), int(92 * sx), int(64 * sy)))
            elif stage.id == "village":
                pygame.draw.rect(surf, stage.far_color, (fx + int(8 * sx), int(66 * sy), int(32 * sx), base_y - int(66 * sy)))
                pygame.draw.polygon(
                    surf, stage.near_color,
                    [(fx + int(4 * sx), int(68 * sy)), (fx + int(24 * sx), int(48 * sy)), (fx + int(44 * sx), int(68 * sy))],
                )
                flick = 0.85 + 0.15 * math.sin(t * 5.2 + idx * 1.9)
                win_col = (int(248 * flick), int(214 * flick), int(118 * flick))
                pygame.draw.rect(surf, win_col, (fx + int(19 * sx), int(78 * sy), max(2, int(8 * sx)), max(2, int(8 * sy))))
                # Chimney smoke puff rising into the breeze
                if not reduced_motion:
                    for s in range(2):
                        prog = (t * 0.45 + s * 0.5 + idx * 0.2) % 1.0
                        smx = int((x + 34 - prog * 18) * sx)
                        smy = int((52 - prog * 18) * sy)
                        pygame.draw.circle(surf, (196, 184, 178), (smx, smy), max(1, int((2.0 + prog * 2.5) * sy)))
            elif stage.id == "taiga":
                pygame.draw.polygon(surf, stage.far_color, [(fx, base_y), (fx + int(36 * sx), int(38 * sy)), (fx + int(76 * sx), base_y)])
                pygame.draw.polygon(surf, (242, 248, 255), [(fx + int(24 * sx), int(58 * sy)), (fx + int(36 * sx), int(38 * sy)), (fx + int(50 * sx), int(58 * sy))])
            elif stage.id == "ice_spikes":
                pygame.draw.polygon(surf, stage.far_color, [(fx + int(10 * sx), base_y), (fx + int(26 * sx), int(26 * sy)), (fx + int(42 * sx), base_y)])
                pygame.draw.polygon(surf, (198, 240, 255), [(fx + int(26 * sx), int(26 * sy)), (fx + int(16 * sx), base_y), (fx + int(28 * sx), base_y)])
            elif stage.id == "the_end":
                bob = math.sin(t * 1.4 + idx * 1.7) * 3.5
                iy = int((40 + (idx % 2) * 14 + bob) * sy)
                pygame.draw.ellipse(surf, (198, 192, 138), (fx + int(6 * sx), iy, int(48 * sx), int(14 * sy)))
                pygame.draw.rect(surf, (24, 14, 38), (fx + int(54 * sx), int(28 * sy), max(4, int(12 * sx)), base_y - int(28 * sy)))
                cr = max(2, int((3.5 + 0.9 * math.sin(t * 3.8 + idx)) * sy))
                pygame.draw.circle(surf, (232, 112, 255), (fx + int(60 * sx), int(24 * sy)), cr)
                if mode == "modern":
                    pygame.draw.circle(surf, (255, 212, 255), (fx + int(60 * sx), int(24 * sy)), max(1, cr // 2))
            elif stage.id == "nether":
                pygame.draw.rect(surf, stage.far_color, (fx + int(12 * sx), int(12 * sy), int(22 * sx), base_y - int(12 * sy)))
                if idx % 2 == 0:
                    pygame.draw.rect(surf, (248, 128, 32), (fx + int(48 * sx), int(12 * sy), max(3, int(8 * sx)), base_y - int(12 * sy)))
                    # Animated flowing lava streaks
                    flow = (t * 48.0) % 24.0
                    ly = 12.0 + flow
                    while ly < settings.PATH_TOP_Y:
                        seg_h = max(2, int(8 * sy))
                        pygame.draw.rect(surf, (255, 224, 88), (fx + int(50 * sx), int(ly * sy), max(1, int(3 * sx)), seg_h))
                        ly += 24.0
            elif stage.id == "savanna":
                pygame.draw.polygon(
                    surf, stage.far_color,
                    [(fx, base_y), (fx + int(16 * sx), int(58 * sy)), (fx + int(62 * sx), int(58 * sy)), (fx + int(78 * sx), base_y)],
                )
            elif stage.id == "swamp":
                pygame.draw.ellipse(surf, stage.far_color, (fx, int(66 * sy), int(84 * sx), int(52 * sy)))
            else:
                pygame.draw.polygon(
                    surf, stage.far_color,
                    [(fx, base_y), (fx + int(28 * sx), int(46 * sy)), (fx + int(56 * sx), int(62 * sy)), (fx + int(80 * sx), base_y)],
                )
            x += 80.0
            idx += 1

    def _draw_mid_layer(
        self, surf: pygame.Surface, stage: StageDef, offset: float, sx: float, sy: float, mode: str, reduced_motion: bool
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        t = 0.0 if reduced_motion else self.anim_time
        x = -offset
        idx = 0
        while x < settings.INTERNAL_WIDTH + 96:
            cx = int((x + 24) * sx)
            sway = (0.0 if reduced_motion else math.sin(t * 2.2 + idx * 1.3) * 2.4) * sx
            if stage.id == "jungle":
                pygame.draw.rect(surf, (68, 46, 28), (cx - int(3.5 * sx), int(42 * sy), max(2, int(7 * sx)), base_y - int(42 * sy)))
                pygame.draw.circle(surf, stage.mid_color, (int(cx + sway), int(44 * sy)), max(4, int(18 * sy)))
                pygame.draw.circle(surf, stage.near_color, (int(cx + 11 * sx + sway * 1.1), int(50 * sy)), max(3, int(13 * sy)))
                pygame.draw.circle(surf, stage.accent_color, (int(cx - 6 * sx + sway * 0.8), int(38 * sy)), max(2, int(7 * sy)))
            elif stage.id == "plains":
                if idx % 2 == 0:
                    pygame.draw.polygon(
                        surf, (142, 104, 62),
                        [(cx - int(7 * sx), base_y), (cx - int(4 * sx), int(54 * sy)), (cx + int(4 * sx), int(54 * sy)), (cx + int(7 * sx), base_y)],
                    )
                    ang = 0.0 if reduced_motion else t * 1.5
                    for b in range(4):
                        a = ang + b * (math.pi / 2)
                        pygame.draw.line(surf, (238, 224, 186), (cx, int(56 * sy)), (cx + int(math.cos(a) * 16 * sx), int(56 * sy) + int(math.sin(a) * 16 * sy)), max(1, int(2 * sx)))
                else:
                    pygame.draw.rect(surf, stage.mid_color, (int(x * sx), int(84 * sy), int(78 * sx), int(24 * sy)))
                    # Swaying golden wheat tops
                    for w_i in range(6):
                        wx = int((x + 8 + w_i * 12) * sx)
                        w_sway = math.sin(t * 3.1 + idx + w_i * 0.7) * 2.5 * sx if not reduced_motion else 0.0
                        pygame.draw.line(surf, stage.accent_color, (wx, int(86 * sy)), (int(wx - w_sway), int(78 * sy)), max(1, int(sx)))
            elif stage.id == "cherry":
                pygame.draw.rect(surf, (88, 52, 62), (cx - int(3.5 * sx), int(52 * sy), max(2, int(7 * sx)), base_y - int(52 * sy)))
                pygame.draw.circle(surf, stage.mid_color, (int(cx + sway), int(50 * sy)), max(4, int(19 * sy)))
                pygame.draw.circle(surf, stage.accent_color, (int(cx - 8 * sx + sway * 1.2), int(46 * sy)), max(3, int(12 * sy)))
                if idx % 3 == 1:
                    pygame.draw.rect(surf, (172, 48, 52), (cx + int(22 * sx), int(64 * sy), max(2, int(4 * sx)), base_y - int(64 * sy)))
                    pygame.draw.rect(surf, (172, 48, 52), (cx + int(44 * sx), int(64 * sy), max(2, int(4 * sx)), base_y - int(64 * sy)))
                    pygame.draw.rect(surf, (192, 56, 58), (cx + int(16 * sx), int(62 * sy), int(38 * sx), max(2, int(5 * sy))))
                    # Hanging wind lantern swaying under torii
                    lx = int(cx + 35 * sx + sway * 0.9)
                    pygame.draw.circle(surf, (255, 224, 152), (lx, int(71 * sy)), max(1, int(2.2 * sy)))
            elif stage.id == "desert":
                pygame.draw.ellipse(surf, stage.mid_color, (int(x * sx), int(80 * sy), int(96 * sx), int(44 * sy)))
                if idx % 2 == 0:
                    pygame.draw.rect(surf, (58, 148, 72), (cx, int(72 * sy), max(2, int(4 * sx)), int(18 * sy)))
            elif stage.id == "swamp":
                # Gnarled twisted dead swamp tree + creeping hanging moss
                pygame.draw.rect(surf, (22, 34, 28), (cx - int(4 * sx), int(38 * sy), max(2, int(8 * sx)), base_y - int(38 * sy)))
                pygame.draw.line(surf, (22, 34, 28), (cx, int(52 * sy)), (cx - int(18 * sx), int(36 * sy)), max(2, int(3.2 * sx)))
                pygame.draw.line(surf, (22, 34, 28), (cx, int(48 * sy)), (cx + int(16 * sx), int(30 * sy)), max(2, int(2.8 * sx)))
                pygame.draw.line(surf, (22, 34, 28), (cx + int(10 * sx), int(38 * sy)), (cx + int(22 * sx), int(40 * sy)), max(1, int(1.8 * sx)))
                vine_sway = sway * 1.5
                pygame.draw.line(surf, stage.accent_color, (cx - int(12 * sx), int(40 * sy)), (int(cx - 12 * sx - vine_sway), int(76 * sy)), max(1, int(sx)))
                pygame.draw.line(surf, (68, 108, 72), (cx + int(13 * sx), int(34 * sy)), (int(cx + 13 * sx - vine_sway * 0.8), int(64 * sy)), max(1, int(sx)))
                if idx % 2 == 1:
                    ey = int(98 * sy)
                    pygame.draw.ellipse(surf, (16, 26, 20), (cx + int(10 * sx), ey, int(22 * sx), int(6 * sy)))
                    if math.sin(t * 1.6 + idx * 2.1) > -0.65:
                        pygame.draw.rect(surf, (224, 214, 72), (cx + int(22 * sx), ey, max(1, int(2 * sx)), max(1, int(2 * sy))))
            elif stage.id == "taiga":
                pygame.draw.rect(surf, (68, 44, 28), (cx - int(2 * sx), int(86 * sy), max(2, int(5 * sx)), base_y - int(86 * sy)))
                for tier in range(3):
                    ty = int((46 + tier * 14) * sy)
                    tw = int((10 + tier * 6) * sx)
                    tsway = int(sway * (0.6 - tier * 0.15))
                    pygame.draw.polygon(surf, stage.mid_color, [(cx + tsway, ty), (cx - tw, ty + int(18 * sy)), (cx + tw, ty + int(18 * sy))])
                    pygame.draw.polygon(surf, (242, 250, 255), [(cx + tsway, ty), (cx - int(tw * 0.5), ty + int(8 * sy)), (cx + int(tw * 0.5), ty + int(8 * sy))])
            elif stage.id == "badlands":
                if idx % 2 == 0:
                    pygame.draw.rect(surf, (108, 70, 38), (cx - int(16 * sx), int(68 * sy), max(2, int(4 * sx)), base_y - int(68 * sy)))
                    pygame.draw.rect(surf, (108, 70, 38), (cx + int(16 * sx), int(68 * sy), max(2, int(4 * sx)), base_y - int(68 * sy)))
                    pygame.draw.rect(surf, (132, 86, 48), (cx - int(20 * sx), int(66 * sy), int(44 * sx), max(2, int(5 * sy))))
            elif stage.id == "savanna":
                pygame.draw.line(surf, (98, 86, 76), (cx, base_y), (cx + int(6 * sx), int(58 * sy)), max(2, int(4 * sx)))
                pygame.draw.ellipse(surf, (124, 134, 48), (int(cx - 22 * sx + sway * 0.7), int(48 * sy), int(52 * sx), int(14 * sy)))
                pygame.draw.ellipse(surf, (158, 166, 62), (int(cx - 14 * sx + sway * 0.9), int(45 * sy), int(36 * sx), int(10 * sy)))
            elif stage.id == "village":
                pygame.draw.rect(surf, (108, 74, 48), (cx - int(18 * sx), int(76 * sy), int(36 * sx), base_y - int(76 * sy)))
                pygame.draw.rect(surf, (186, 68, 54), (cx - int(22 * sx), int(68 * sy), int(44 * sx), int(10 * sy)))
                pygame.draw.rect(surf, stage.accent_color, (cx - int(12 * sx), int(68 * sy), int(8 * sx), int(10 * sy)))
                pygame.draw.rect(surf, stage.accent_color, (cx + int(6 * sx), int(68 * sy), int(8 * sx), int(10 * sy)))
                flick = 0.86 + 0.14 * math.sin(t * 6.0 + idx)
                pygame.draw.rect(surf, (int(248 * flick), int(218 * flick), int(128 * flick)), (cx - int(4 * sx), int(82 * sy), int(8 * sx), int(9 * sy)))
            elif stage.id == "nether":
                pygame.draw.rect(surf, (58, 20, 28), (cx - int(20 * sx), int(52 * sy), int(12 * sx), base_y - int(52 * sy)))
                pygame.draw.rect(surf, (58, 20, 28), (cx + int(12 * sx), int(52 * sy), int(12 * sx), base_y - int(52 * sy)))
                pygame.draw.rect(surf, (78, 26, 36), (cx - int(22 * sx), int(48 * sy), int(48 * sx), int(8 * sy)))
                if idx % 2 == 1:
                    pygame.draw.rect(surf, (168, 38, 48), (cx + int(36 * sx), int(74 * sy), max(2, int(4 * sx)), base_y - int(74 * sy)))
                    pygame.draw.ellipse(surf, (198, 42, 62), (cx + int(24 * sx), int(66 * sy), int(28 * sx), int(12 * sy)))
            elif stage.id == "lush_caves":
                vx = int(cx - sway * 1.1)
                pygame.draw.line(surf, (68, 148, 68), (cx, int(14 * sy)), (vx, int(58 * sy)), max(1, int(2 * sx)))
                pulse = 0.78 + 0.22 * math.sin(t * 2.8 + idx * 1.4)
                if mode == "modern":
                    pygame.draw.circle(surf, (255, 224, 98), (vx, int(54 * sy)), max(3, int((4.6 * pulse) * sy)), 1)
                pygame.draw.circle(surf, (254, 218, 82), (vx, int(54 * sy)), max(2, int(3.2 * sy)))
                pygame.draw.circle(surf, (64, 142, 68), (cx + int(26 * sx), base_y - int(6 * sy)), max(4, int(14 * sy)))
                pygame.draw.circle(surf, (238, 118, 212), (cx + int(24 * sx), base_y - int(10 * sy)), max(2, int(3 * sy)))
            elif stage.id == "ice_spikes":
                pygame.draw.polygon(surf, stage.mid_color, [(cx - int(10 * sx), base_y), (cx, int(48 * sy)), (cx + int(10 * sx), base_y)])
                pygame.draw.polygon(surf, (214, 246, 255), [(cx, int(48 * sy)), (cx - int(4 * sx), base_y), (cx + int(2 * sx), base_y)])
            elif stage.id == "the_end":
                pygame.draw.rect(surf, (116, 68, 128), (cx, int(58 * sy), max(2, int(4 * sx)), base_y - int(58 * sy)))
                pygame.draw.rect(surf, (116, 68, 128), (cx - int(10 * sx), int(72 * sy), int(24 * sx), max(2, int(4 * sy))))
                pygame.draw.rect(surf, (206, 142, 224), (cx - int(12 * sx), int(66 * sy), max(3, int(6 * sx)), max(3, int(6 * sy))))
            else:  # midnight - spooky dark pines, gnarled limbs & crooked tombstones
                tsway = int(sway * 0.5)
                pygame.draw.polygon(surf, stage.mid_color, [(cx - int(16 * sx), base_y), (cx + tsway, int(34 * sy)), (cx + int(16 * sx), base_y)])
                pygame.draw.polygon(surf, stage.near_color, [(cx - int(10 * sx), base_y), (cx + int(8 * sx) + tsway, int(50 * sy)), (cx + int(22 * sx), base_y)])
                if idx % 2 == 0:
                    # Crooked gravestone silhouette along the misty verge
                    gx = cx + int(28 * sx)
                    pygame.draw.rect(surf, (42, 48, 66), (gx, base_y - int(14 * sy), max(4, int(10 * sx)), int(14 * sy)), border_radius=max(2, int(4 * sx)))
                    pygame.draw.line(surf, (24, 28, 42), (gx + int(5 * sx), base_y - int(11 * sy)), (gx + int(5 * sx), base_y - int(5 * sy)), max(1, int(sx)))
                    pygame.draw.line(surf, (24, 28, 42), (gx + int(2.5 * sx), base_y - int(9 * sy)), (gx + int(7.5 * sx), base_y - int(9 * sy)), max(1, int(sx)))
                else:
                    # Bare crooked dead branch poking into moonlit sky
                    pygame.draw.line(surf, (18, 22, 36), (cx + int(14 * sx), base_y), (cx + int(20 * sx), int(58 * sy)), max(1, int(2 * sx)))
                    pygame.draw.line(surf, (18, 22, 36), (cx + int(18 * sx), int(68 * sy)), (cx + int(30 * sx), int(56 * sy)), max(1, int(1.4 * sx)))
            x += 96.0
            idx += 1

    def _draw_near_layer(
        self, surf: pygame.Surface, stage: StageDef, offset: float, sx: float, sy: float, mode: str, reduced_motion: bool
    ) -> None:
        base_y = int(settings.PATH_TOP_Y * sy)
        t = 0.0 if reduced_motion else self.anim_time
        x = -offset
        idx = 0
        while x < settings.INTERNAL_WIDTH + 64:
            px = int(x * sx)
            sway = (0.0 if reduced_motion else math.sin(t * 3.4 + idx * 1.5) * 3.2) * sx
            if stage.id == "jungle":
                pygame.draw.line(surf, stage.near_color, (px + int(12 * sx), 0), (int(px + 12 * sx - sway * 1.2), int(34 * sy)), max(1, int(sx)))
                if not reduced_motion and idx % 2 == 0:
                    bx = px + int((t * 18) % 64 * sx)
                    by = int((26 + math.sin(t * 5 + idx) * 6) * sy)
                    flap = math.sin(t * 12 + idx) * 2.2 * sy
                    pygame.draw.line(surf, (250, 240, 180), (bx - int(3 * sx), int(by - flap)), (bx, by + int(2 * sy)), max(1, int(sx)))
                    pygame.draw.line(surf, (250, 240, 180), (bx, by + int(2 * sy)), (bx + int(3 * sx), int(by - flap)), max(1, int(sx)))
            elif stage.id in ("plains", "savanna"):
                pygame.draw.line(surf, stage.accent_color, (px, base_y), (int(px - 3 * sx - sway), base_y - int(8.5 * sy)), max(1, int(sx)))
                pygame.draw.line(surf, stage.accent_color, (px + int(6 * sx), base_y), (int(px + 8 * sx - sway * 1.15), base_y - int(10.5 * sy)), max(1, int(sx)))
            elif stage.id == "cherry":
                pygame.draw.rect(surf, (132, 68, 78), (px, base_y - int(11 * sy), max(1, int(4 * sx)), int(11 * sy)))
                pygame.draw.line(surf, (164, 88, 98), (px, base_y - int(9 * sy)), (px + int(64 * sx), base_y - int(9 * sy)), max(1, int(2 * sy)))
            elif stage.id == "village":
                pygame.draw.rect(surf, (92, 66, 46), (px, base_y - int(10 * sy), max(1, int(3 * sx)), int(10 * sy)))
                pygame.draw.line(surf, (124, 92, 66), (px, base_y - int(6 * sy)), (px + int(64 * sx), base_y - int(6 * sy)), max(1, int(sx)))
                if idx % 2 == 0:
                    lx, ly = px + int(24 * sx), base_y - int(14 * sy)
                    pygame.draw.rect(surf, (62, 46, 36), (lx - 1, ly - 1, max(2, int(4 * sx)), max(2, int(14 * sy))))
                    if mode == "modern":
                        halo_r = max(4, int((6.0 + 1.0 * math.sin(t * 4.2 + idx)) * sy))
                        hkey = (halo_r, (254, 212, 98))
                        halo = self._halo_cache.get(hkey)
                        if halo is None:
                            halo = pygame.Surface((halo_r * 2 + 2, halo_r * 2 + 2), pygame.SRCALPHA)
                            pygame.draw.circle(halo, (254, 212, 98, 72), (halo_r + 1, halo_r + 1), halo_r)
                            if len(self._halo_cache) < 64:
                                self._halo_cache[hkey] = halo
                        surf.blit(halo, (lx + int(2 * sx) - halo_r - 1, ly + int(2 * sy) - halo_r - 1))
                    pygame.draw.circle(surf, (254, 218, 108), (lx + int(2 * sx), ly + int(2 * sy)), max(2, int(3 * sy)))
            elif stage.id in ("desert", "badlands"):
                pygame.draw.ellipse(surf, stage.near_color, (px + int(10 * sx), base_y - int(4 * sy), int(18 * sx), int(6 * sy)))
            else:
                pygame.draw.circle(surf, stage.near_color, (px + int(16 * sx), base_y), max(2, int(7 * sy)))
            x += 64.0
            idx += 1

    def clear_cache(self) -> None:
        self._sky_cache.clear()
        self._fog_cache.clear()
        self._beam_cache.clear()
        self._halo_cache.clear()
        self._fx_surf = None


def _lerp_color(
    c0: Tuple[int, int, int], c1: Tuple[int, int, int], t: float
) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c0[0] + (c1[0] - c0[0]) * t),
        int(c0[1] + (c1[1] - c0[1]) * t),
        int(c0[2] + (c1[2] - c0[2]) * t),
    )
