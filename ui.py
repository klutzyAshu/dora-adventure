"""UI primitives, SafeFont wrapper (handles font/freetype/bitmap fallback), and HUD."""
from __future__ import annotations

from typing import Optional, Tuple

import pygame


# Minimal 3x5 / 5x7 fallback glyphs for 8-bit mode and zero-TTF environments
_BITMAP_GLYPHS: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00010", "00100", "00100", "00000", "00100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "[": ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    "]": ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "<": ["00001", "00010", "00100", "01000", "00100", "00010", "00001"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class SafeFont:
    """Renders text using pygame.font, pygame._freetype, or a built-in bitmap font."""

    def __init__(self, size: int = 16, pixel: bool = False, font_path: Optional[str] = None) -> None:
        self.size = max(6, int(size))
        self.pixel = pixel
        self._font = None
        self._mode = "bitmap"
        if pixel and not font_path:
            self._mode = "bitmap"
            return

        # Try pygame.font first (standard builds with SDL_ttf)
        try:
            import pygame.font as pg_font

            if not pg_font.get_init():
                pg_font.init()
            self._font = pg_font.Font(font_path, self.size)
            self._mode = "pg_font"
            return
        except Exception:
            pass

        # Fallback: pygame._freetype directly (works without SDL_ttf)
        try:
            import pygame._freetype as ft

            if not ft.get_init():
                ft.init()
            self._font = ft.Font(font_path, max(6, int(self.size * 0.78)))
            self._mode = "freetype"
            return
        except Exception:
            pass

        self._mode = "bitmap"

    def render(self, text: str, antialias: bool, color: Tuple[int, int, int]) -> pygame.Surface:
        if self._mode == "pg_font" and self._font is not None:
            return self._font.render(text, antialias, color)
        if self._mode == "freetype" and self._font is not None:
            self._font.antialiased = bool(antialias)
            surf, _rect = self._font.render(text, color)
            return surf
        return self._render_bitmap(text, color)

    def _render_bitmap(self, text: str, color: Tuple[int, int, int]) -> pygame.Surface:
        scale = max(1, round(self.size / 9))
        char_w = 5 * scale
        char_h = 7 * scale
        gap = scale
        if not text:
            return pygame.Surface((1, char_h), pygame.SRCALPHA)
        width = len(text) * (char_w + gap) - gap
        surf = pygame.Surface((max(1, width), char_h), pygame.SRCALPHA)
        for idx, ch in enumerate(text.upper()):
            glyph = _BITMAP_GLYPHS.get(ch, _BITMAP_GLYPHS["?"])
            ox = idx * (char_w + gap)
            for ry, row in enumerate(glyph):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        pygame.draw.rect(surf, color, (ox + rx * scale, ry * scale, scale, scale))
        return surf

    def get_height(self) -> int:
        if self._mode == "pg_font" and self._font is not None:
            return self._font.get_height()
        if self._mode == "freetype" and self._font is not None:
            return self._font.get_sized_height()
        return 7 * max(1, round(self.size / 9))

    def size_of(self, text: str) -> Tuple[int, int]:
        if self._mode == "pg_font" and self._font is not None:
            return self._font.size(text)
        if self._mode == "freetype" and self._font is not None:
            return self._font.get_rect(text).size
        scale = max(1, round(self.size / 9))
        return (max(1, len(text) * (6 * scale) - scale), 7 * scale)
