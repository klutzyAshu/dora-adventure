"""Graphics mode manager: retro8, classic16, modern, scaling, and CRT overlay."""
from __future__ import annotations

from typing import Optional, Tuple

import pygame

from dora import settings


class GraphicsManager:
    """Manages internal render surface, pixel-perfect scaling, and CRT scanlines."""

    MODES = ("retro8", "classic16", "modern")

    def __init__(self, mode: str = "retro8") -> None:
        self.mode: str = mode if mode in self.MODES else "retro8"
        self.crt_enabled: bool = False
        self.scanline_intensity: float = 0.45  # 0.0..1.0
        self.pixel_perfect: bool = True
        self.particles_enabled: bool = True
        self.screen_shake_enabled: bool = True
        self.flicker_enabled: bool = False
        self._render_surf: Optional[pygame.Surface] = None
        self._render_size: Tuple[int, int] = (0, 0)
        self._scanline_cache: Optional[pygame.Surface] = None
        self._scanline_key: Tuple[int, int, int] = (0, 0, -1)
        self._flicker_cache: dict[Tuple[int, int, int], pygame.Surface] = {}
        self._brightness_cache: dict[Tuple[int, int, Tuple[int, int, int, int]], pygame.Surface] = {}
        self._time: float = 0.0

    def set_mode(self, mode: str) -> None:
        if mode in self.MODES and mode != self.mode:
            self.mode = mode
            self._render_surf = None
            self._scanline_cache = None

    def get_render_surface(self, window_size: Tuple[int, int]) -> pygame.Surface:
        spec = settings.GRAPHICS_MODES[self.mode]
        size = spec["internal_size"] if spec["internal_size"] is not None else window_size
        size = (max(64, size[0]), max(64, size[1]))
        if self._render_surf is None or self._render_size != size:
            self._render_surf = pygame.Surface(size)
            self._render_size = size
        return self._render_surf

    def get_scales(self, render_size: Tuple[int, int]) -> Tuple[float, float]:
        return (
            render_size[0] / settings.INTERNAL_WIDTH,
            render_size[1] / settings.INTERNAL_HEIGHT,
        )

    def present(
        self,
        render_surf: pygame.Surface,
        screen: pygame.Surface,
        dt: float = 0.0,
        shake_offset: Tuple[int, int] = (0, 0),
        brightness: float = 1.0,
        reduced_motion: bool = False,
    ) -> None:
        self._time += dt
        win_w, win_h = screen.get_size()
        ren_w, ren_h = render_surf.get_size()
        sx, sy = shake_offset if (self.screen_shake_enabled and not reduced_motion) else (0, 0)

        if (ren_w, ren_h) == (win_w, win_h):
            screen.blit(render_surf, (sx, sy))
        elif settings.GRAPHICS_MODES[self.mode]["nearest"]:
            # Always cover the entire window cleanly with crisp nearest-neighbor scaling
            # so there are never black pillarbox/letterbox gaps on any resolution.
            scaled = pygame.transform.scale(render_surf, (win_w, win_h))
            screen.blit(scaled, (sx, sy))
        else:
            scaled = pygame.transform.smoothscale(render_surf, (win_w, win_h))
            screen.blit(scaled, (sx, sy))

        # CRT scanlines & subtle optional flicker on 8-bit mode only
        if self.mode == "retro8" and self.crt_enabled and self.scanline_intensity > 0.01:
            self._apply_crt(screen, reduced_motion)

        # Brightness adjustment overlay (cached — zero per-frame alloc)
        if abs(brightness - 1.0) > 0.02:
            if brightness < 1.0:
                alpha = int(max(0, min(180, (1.0 - brightness) * 200)))
                rgba = (0, 0, 0, alpha)
            else:
                alpha = int(max(0, min(90, (brightness - 1.0) * 90)))
                rgba = (255, 255, 240, alpha)
            bkey = (win_w, win_h, rgba)
            tint = self._brightness_cache.get(bkey)
            if tint is None:
                tint = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
                tint.fill(rgba)
                if len(self._brightness_cache) < 16:
                    self._brightness_cache[bkey] = tint
            screen.blit(tint, (0, 0))

    def _apply_crt(self, screen: pygame.Surface, reduced_motion: bool) -> None:
        win_w, win_h = screen.get_size()
        alpha = int(max(10, min(170, self.scanline_intensity * 140)))
        key = (win_w, win_h, alpha)
        if self._scanline_cache is None or self._scanline_key != key:
            overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
            for y in range(0, win_h, 3):
                pygame.draw.line(overlay, (0, 0, 0, alpha), (0, y), (win_w, y), 1)
            self._scanline_cache = overlay
            self._scanline_key = key
        screen.blit(self._scanline_cache, (0, 0))
        if self.flicker_enabled and not reduced_motion:
            flick = int(12 * (0.5 + 0.5 * (int(self._time * 30) % 2)))
            fkey = (win_w, win_h, flick)
            veil = self._flicker_cache.get(fkey)
            if veil is None:
                veil = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
                veil.fill((255, 255, 255, flick))
                if len(self._flicker_cache) < 8:
                    self._flicker_cache[fkey] = veil
            screen.blit(veil, (0, 0))
