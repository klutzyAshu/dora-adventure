"""UI primitives, SafeFont, themed menus, HUD, buttons, and transitions."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import pygame

import settings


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
    """Renders text using pygame.font, pygame._freetype, or a built-in bitmap glyph grid."""

    def __init__(self, size: int = 16, pixel: bool = False, font_path: Optional[str] = None) -> None:
        self.size = max(6, int(size))
        self.pixel = pixel
        self._font = None
        self._mode = "bitmap"
        if pixel and not font_path:
            return
        try:
            import pygame.font as pg_font

            if not pg_font.get_init():
                pg_font.init()
            self._font = pg_font.Font(font_path, self.size)
            self._mode = "pg_font"
            return
        except Exception:
            pass
        try:
            import pygame._freetype as ft

            if not ft.get_init():
                ft.init()
            self._font = ft.Font(font_path, max(6, int(self.size * 0.78)))
            self._mode = "freetype"
            return
        except Exception:
            pass

    def render(self, text: str, antialias: bool, color: Tuple[int, int, int]) -> pygame.Surface:
        if self._mode == "pg_font" and self._font is not None:
            return self._font.render(text, antialias, color)
        if self._mode == "freetype" and self._font is not None:
            self._font.antialiased = bool(antialias)
            surf, _rect = self._font.render(text, color)
            return surf
        return self._render_bitmap(text, color)

    def _render_bitmap(self, text: str, color: Tuple[int, int, int]) -> pygame.Surface:
        scale = max(1, round(self.size / 11))
        cw, ch, gap = 5 * scale, 7 * scale, scale
        if not text:
            return pygame.Surface((1, ch), pygame.SRCALPHA)
        surf = pygame.Surface((max(1, len(text) * (cw + gap) - gap), ch), pygame.SRCALPHA)
        for idx, ch_val in enumerate(text.upper()):
            glyph = _BITMAP_GLYPHS.get(ch_val, _BITMAP_GLYPHS["?"])
            ox = idx * (cw + gap)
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
        return 7 * max(1, round(self.size / 11))


@dataclass(frozen=True)
class UITheme:
    panel_bg: Tuple[int, int, int, int]
    border: Tuple[int, int, int]
    accent: Tuple[int, int, int]
    text: Tuple[int, int, int]
    muted: Tuple[int, int, int]
    btn_bg: Tuple[int, int, int]
    btn_hover: Tuple[int, int, int]
    radius: int
    pixel_font: bool
    antialias: bool


def get_theme(mode: str, high_contrast: bool = False) -> UITheme:
    if high_contrast:
        return UITheme(
            panel_bg=(0, 0, 0, 235),
            border=(255, 255, 0),
            accent=(255, 255, 0),
            text=(255, 255, 255),
            muted=(220, 220, 220),
            btn_bg=(16, 16, 16),
            btn_hover=(64, 64, 0),
            radius=0 if mode != "modern" else 6,
            pixel_font=mode == "retro8",
            antialias=mode == "modern",
        )
    if mode == "retro8":
        return UITheme(
            panel_bg=(16, 18, 30, 215),
            border=(210, 218, 236),
            accent=(252, 208, 68),
            text=(248, 248, 244),
            muted=(178, 188, 208),
            btn_bg=(32, 38, 64),
            btn_hover=(68, 76, 118),
            radius=0,
            pixel_font=True,
            antialias=False,
        )
    if mode == "classic16":
        return UITheme(
            panel_bg=(22, 28, 48, 215),
            border=(236, 200, 128),
            accent=(252, 214, 88),
            text=(248, 246, 238),
            muted=(188, 198, 214),
            btn_bg=(42, 52, 82),
            btn_hover=(86, 98, 146),
            radius=2,
            pixel_font=False,
            antialias=False,
        )
    return UITheme(
        panel_bg=(18, 24, 38, 205),
        border=(120, 198, 244),
        accent=(252, 212, 74),
        text=(248, 250, 252),
        muted=(186, 202, 222),
        btn_bg=(34, 46, 72),
        btn_hover=(60, 86, 128),
        radius=8,
        pixel_font=False,
        antialias=True,
    )


class TransitionFader:
    """0.25s menu fade transition respecting reduced motion."""

    def __init__(self, duration: float = 0.25) -> None:
        self.duration = duration
        self.alpha: float = 0.0

    def trigger(self, reduced_motion: bool = False) -> None:
        self.alpha = 0.0 if reduced_motion else 1.0

    def update(self, dt: float) -> None:
        if self.alpha > 0.0:
            self.alpha = max(0.0, self.alpha - dt / self.duration)

    def draw(self, surf: pygame.Surface) -> None:
        if self.alpha <= 0.01:
            return
        veil = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        veil.fill((10, 12, 20, int(220 * self.alpha)))
        surf.blit(veil, (0, 0))


class FontBank:
    """Caches font sizes for the active mode, UI scale, and accessibility options."""

    def __init__(self) -> None:
        self._cache: Dict[Tuple[str, int, float, bool], SafeFont] = {}

    def get(self, mode: str, base_size: int, ui_scale: float = 1.0, large_text: bool = False) -> SafeFont:
        pixel = mode == "retro8"
        key = (mode, base_size, round(ui_scale, 2), large_text)
        f = self._cache.get(key)
        if f is None:
            mult = 1.25 if large_text else 1.0
            f = SafeFont(int(base_size * ui_scale * mult), pixel=pixel)
            self._cache[key] = f
        return f


def draw_panel(
    surf: pygame.Surface,
    rect: pygame.Rect,
    theme: UITheme,
    border_width: int = 2,
) -> None:
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(panel, theme.panel_bg, panel.get_rect(), border_radius=theme.radius)
    surf.blit(panel, rect.topleft)
    pygame.draw.rect(surf, theme.border, rect, border_width, border_radius=theme.radius)


def draw_button_list(
    surf: pygame.Surface,
    labels: List[str],
    selected_idx: int,
    center_x: int,
    start_y: int,
    btn_w: int,
    btn_h: int,
    gap: int,
    font: SafeFont,
    theme: UITheme,
) -> List[pygame.Rect]:
    """Draw vertical buttons and return their rects for mouse hit-testing."""
    rects: List[pygame.Rect] = []
    for i, label in enumerate(labels):
        r = pygame.Rect(center_x - btn_w // 2, start_y + i * (btn_h + gap), btn_w, btn_h)
        is_sel = i == selected_idx
        bg = theme.btn_hover if is_sel else theme.btn_bg
        pygame.draw.rect(surf, bg, r, border_radius=theme.radius)
        border_col = theme.accent if is_sel else theme.border
        pygame.draw.rect(surf, border_col, r, 2 if is_sel else 1, border_radius=theme.radius)
        txt = font.render(label, theme.antialias, theme.accent if is_sel else theme.text)
        surf.blit(txt, txt.get_rect(center=r.center))
        rects.append(r)
    return rects


def draw_hud(
    surf: pygame.Surface,
    theme: UITheme,
    font_sm: SafeFont,
    score: int,
    distance_m: int,
    coins: int,
    speed: float,
    stage_name: str,
    fox_danger: float,
    powerups,
    sprites,
    mode: str,
    opts: Dict[str, bool],
    fps: float = 60.0,
    sound_indicator: str = "",
) -> None:
    w, h = surf.get_size()
    pad = max(6, int(w * 0.012))

    # Top-left stats
    lines = [f"SCORE {score}", f"COINS {coins}"]
    if opts.get("show_distance", True):
        lines.append(f"DIST {distance_m}M")
    lines.append(f"SPD {int(speed)}")
    if opts.get("show_fps", False):
        lines.append(f"FPS {int(fps)}")
    y = pad
    for line in lines:
        lbl = font_sm.render(line, theme.antialias, theme.text)
        shadow = font_sm.render(line, theme.antialias, (10, 12, 18))
        surf.blit(shadow, (pad + 1, y + 1))
        surf.blit(lbl, (pad, y))
        y += lbl.get_height() + 2

    # Top-center stage name
    st = font_sm.render(stage_name, theme.antialias, theme.accent)
    sh = font_sm.render(stage_name, theme.antialias, (10, 12, 18))
    surf.blit(sh, sh.get_rect(midtop=(w // 2 + 1, pad + 1)))
    surf.blit(st, st.get_rect(midtop=(w // 2, pad)))

    # Top-right fox danger meter (green -> yellow -> red)
    if opts.get("show_fox_meter", True):
        bar_w = max(84, int(w * 0.16))
        bar_h = max(10, int(h * 0.024))
        bx = w - bar_w - pad
        by = pad + font_sm.get_height() + 2
        lbl = font_sm.render(f"FOX {int(fox_danger)}%", theme.antialias, theme.text)
        surf.blit(lbl, (bx, pad))
        pygame.draw.rect(surf, (18, 20, 28), (bx - 1, by - 1, bar_w + 2, bar_h + 2), border_radius=theme.radius)
        ratio = max(0.0, min(1.0, fox_danger / 100.0))
        if ratio < 0.45:
            col = settings.COLOR_DANGER_LOW
        elif ratio < 0.75:
            col = settings.COLOR_DANGER_MID
        else:
            col = settings.COLOR_DANGER_HIGH
        fill_w = int(bar_w * ratio)
        if fill_w > 0:
            pygame.draw.rect(surf, col, (bx, by, fill_w, bar_h), border_radius=theme.radius)
        pygame.draw.rect(surf, theme.border, (bx - 1, by - 1, bar_w + 2, bar_h + 2), 1, border_radius=theme.radius)

    # Active power-up icon & shrinking timer bar
    if powerups.active_kind is not None:
        rad = max(8, int(h * 0.032))
        cx = w - pad - rad
        cy = pad + font_sm.get_height() + max(28, int(h * 0.09))
        powerups.draw_icon(surf, powerups.active_kind, cx, cy, rad, mode=mode, loader=sprites)
        bw = max(68, int(w * 0.12))
        bh = max(6, int(h * 0.015))
        tbx = cx - rad - bw - 6
        tby = cy - bh // 2
        pygame.draw.rect(surf, (18, 20, 28), (tbx - 1, tby - 1, bw + 2, bh + 2))
        col = settings.POWERUP_DEFS[powerups.active_kind]["color"]
        pygame.draw.rect(surf, col, (tbx, tby, int(bw * powerups.remaining_ratio), bh))
        pygame.draw.rect(surf, theme.border, (tbx - 1, tby - 1, bw + 2, bh + 2), 1)

    # Visual sound indicator (accessibility)
    if opts.get("visual_sound_indicators", False) and sound_indicator:
        ind = font_sm.render(f"[{sound_indicator}]", theme.antialias, theme.accent)
        surf.blit(ind, ind.get_rect(midbottom=(w // 2, h - pad)))


def draw_danger_color(danger: float) -> Tuple[int, int, int]:
    if danger < 45.0:
        return settings.COLOR_DANGER_LOW
    if danger < 75.0:
        return settings.COLOR_DANGER_MID
    return settings.COLOR_DANGER_HIGH
