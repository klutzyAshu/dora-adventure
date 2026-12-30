"""UI primitives, SafeFont, themed menus, HUD, buttons, and transitions."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings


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
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "*": ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
    ";": ["00000", "00100", "00100", "00000", "00100", "00100", "01000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    "#": ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "@": ["01110", "10001", "10111", "10101", "10111", "10000", "01110"],
    "~": ["00000", "00000", "01001", "10110", "00000", "00000", "00000"],
    "\\": ["10000", "01000", "01000", "00100", "00010", "00010", "00001"],
    "^": ["00100", "01010", "10001", "00000", "00000", "00000", "00000"],
    "{": ["00110", "00100", "00100", "01000", "00100", "00100", "00110"],
    "}": ["01100", "00100", "00100", "00010", "00100", "00100", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class SafeFont:
    """Renders text using pygame.font, pygame._freetype, or a built-in bitmap glyph grid."""

    def __init__(self, size: int = 16, pixel: bool = False, font_path: Optional[str] = None) -> None:
        self.size = max(6, int(size))
        self.pixel = pixel
        self._font = None
        self._mode = "bitmap"
        self._render_cache: Dict[Tuple[str, bool, Tuple[int, int, int]], pygame.Surface] = {}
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
        text = "" if text is None else str(text)
        if not text:
            return pygame.Surface((1, max(1, self.get_height())), pygame.SRCALPHA)
        col_key = (int(color[0]), int(color[1]), int(color[2]))
        ckey = (text, bool(antialias), col_key)
        cached = self._render_cache.get(ckey)
        if cached is not None:
            return cached
        if self._mode == "pg_font" and self._font is not None:
            raw = self._font.render(text, antialias, col_key)
            res = self._to_clean_alpha(raw)
        elif self._mode == "freetype" and self._font is not None:
            self._font.antialiased = bool(antialias)
            surf, _rect = self._font.render(text, col_key, bgcolor=None)
            res = self._to_clean_alpha(surf)
        else:
            res = self._render_bitmap(text, col_key)
        if len(self._render_cache) >= 512:
            self._render_cache.clear()
        self._render_cache[ckey] = res
        return res

    @staticmethod
    def _to_clean_alpha(surf: pygame.Surface) -> pygame.Surface:
        """Ensure rendered text is always a clean 32-bit SRCALPHA surface with zero background box."""
        w, h = surf.get_size()
        if w <= 0 or h <= 0:
            return pygame.Surface((1, max(1, h)), pygame.SRCALPHA)
        if surf.get_flags() & pygame.SRCALPHA and surf.get_bitsize() == 32 and surf.get_colorkey() is None:
            return surf
        out = pygame.Surface((w, h), pygame.SRCALPHA)
        out.blit(surf, (0, 0))
        return out

    def render_alpha(
        self, text: str, antialias: bool, color: Tuple[int, int, int], alpha: int
    ) -> pygame.Surface:
        """Render transparent text faded cleanly via BLEND_RGBA_MULT (no black/opaque box)."""
        a = max(0, min(255, int(alpha)))
        surf = self.render(text, antialias, color)
        if a < 255:
            out = surf.copy()
            out.fill((255, 255, 255, a), special_flags=pygame.BLEND_RGBA_MULT)
            return out
        return surf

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


_HUD_FONT_CACHE: Dict[Tuple[int, bool], SafeFont] = {}
_CARD_BG_CACHE: Dict[Tuple[int, int, int], pygame.Surface] = {}


def _get_card_bg(size: Tuple[int, int], radius: int) -> pygame.Surface:
    key = (size[0], size[1], radius)
    cached = _CARD_BG_CACHE.get(key)
    if cached is not None:
        return cached
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, (16, 20, 32, 205), surf.get_rect(), border_radius=radius)
    if len(_CARD_BG_CACHE) < 32:
        _CARD_BG_CACHE[key] = surf
    return surf


def _get_hud_font(size: int, pixel: bool) -> SafeFont:
    key = (max(6, int(size)), bool(pixel))
    f = _HUD_FONT_CACHE.get(key)
    if f is None:
        f = SafeFont(key[0], pixel=key[1])
        if len(_HUD_FONT_CACHE) < 64:
            _HUD_FONT_CACHE[key] = f
    return f


def fit_text(
    font: SafeFont,
    text: str,
    max_width: int,
    antialias: bool,
    color: Tuple[int, int, int],
) -> pygame.Surface:
    """Render text and smoothly downscale only if it would exceed max_width."""
    surf = font.render(text, antialias, color)
    max_w = max(8, int(max_width))
    if surf.get_width() <= max_w:
        return surf
    ratio = max_w / max(1, surf.get_width())
    new_w = max(1, int(surf.get_width() * ratio))
    new_h = max(1, int(surf.get_height() * ratio))
    return pygame.transform.smoothscale(surf, (new_w, new_h)) if antialias else pygame.transform.scale(surf, (new_w, new_h))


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
        txt = fit_text(font, label, r.width - 10, theme.antialias, theme.accent if is_sel else theme.text)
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
    boost_charge: int = 0,
    boost_goal: int = settings.SPECIAL_BOOST_COINS,
    boost_active: bool = False,
    boost_ratio: float = 0.0,
    boost_key_name: str = "E",
    stage_index: int = 0,
    stage_total: int = 14,
    biome_slow_active: bool = False,
) -> pygame.Rect:
    w, h = surf.get_size()
    pad = max(6, int(w * 0.012))

    # Top-left stats
    lines = [(f"SCORE {score}", theme.text), (f"COINS {coins}", theme.text)]
    if opts.get("show_distance", True):
        lines.append((f"DIST {distance_m}M", theme.text))
    if biome_slow_active:
        lines.append((f"SPD {int(speed)} SLOW", (128, 232, 255)))
    else:
        lines.append((f"SPD {int(speed)}", theme.text))
    if opts.get("show_fps", False):
        lines.append((f"FPS {int(fps)}", theme.text))
    y = pad
    for line, txt_col in lines:
        lbl = font_sm.render(line, theme.antialias, txt_col)
        surf.blit(lbl, (pad, y))
        y += lbl.get_height() + 2

    # Top-center biome name & badge (clean transparent text, no black shadow underneath)
    st = fit_text(font_sm, stage_name, int(w * 0.42), theme.antialias, theme.accent)
    surf.blit(st, st.get_rect(midtop=(w // 2, pad)))
    badge = font_sm.render(f"BIOME {stage_index + 1}/{stage_total}", theme.antialias, theme.muted)
    surf.blit(badge, badge.get_rect(midtop=(w // 2, pad + st.get_height() + 1)))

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

    # Upgraded Active Skill Card (below Fox meter)
    if powerups.active_kind is not None:
        kind = powerups.active_kind
        spec = settings.POWERUP_DEFS[kind]
        col = spec["color"]
        effect_tags = {
            "speed_boost": "+40% SPD",
            "shield": "SAVE 1 HIT",
            "skateboard": "SAVE +20%",
            "coin_magnet": "PULL COINS",
            "fox_repellent": "PUSH FOX",
            "double_coins": "COINS X2",
        }
        cw = max(112, int(w * 0.22))
        ch = max(28, int(h * 0.095))
        card_rect = pygame.Rect(w - cw - pad, pad + font_sm.get_height() + max(18, int(h * 0.048)), cw, ch)
        surf.blit(_get_card_bg(card_rect.size, max(2, theme.radius)), card_rect.topleft)
        pygame.draw.rect(surf, col, card_rect, 2, border_radius=max(2, theme.radius))
        # Icon medallion
        rad = max(6, int(ch * 0.30))
        powerups.draw_icon(surf, kind, card_rect.left + rad + 5, card_rect.centery, rad, mode=mode, loader=sprites)
        # Properly scaled name + time + effect + smooth bar (zero overflow / overlap)
        tx = card_rect.left + rad * 2 + 10
        inner_pad = max(4, int(ch * 0.08))
        bar_h = max(4, int(ch * 0.16))
        bar_y = card_rect.bottom - bar_h - inner_pad
        title_f = _get_hud_font(int(ch * 0.28), theme.pixel_font)
        sub_f = _get_hud_font(int(ch * 0.21), theme.pixel_font)
        time_s = title_f.render(f"{powerups.active_timer:.1f}S", theme.antialias, theme.text)
        show_time = card_rect.width >= 132
        max_name_w = (card_rect.right - (time_s.get_width() + 8 if show_time else 6)) - tx
        name_s = fit_text(title_f, spec["label"].upper(), max_name_w, theme.antialias, col)
        surf.blit(name_s, (tx, card_rect.top + inner_pad))
        if show_time:
            surf.blit(time_s, (card_rect.right - time_s.get_width() - 5, card_rect.top + inner_pad))
        bar_w = max(24, card_rect.right - tx - 6)
        pygame.draw.rect(surf, (32, 38, 52), (tx, bar_y, bar_w, bar_h), border_radius=2)
        fw = int(bar_w * powerups.remaining_ratio)
        if fw > 0:
            pygame.draw.rect(surf, col, (tx, bar_y, fw, bar_h), border_radius=2)
        if ch >= 34:
            eff_s = fit_text(sub_f, effect_tags.get(kind, ""), bar_w, theme.antialias, theme.muted)
            eff_y = bar_y - eff_s.get_height() - max(1, int(ch * 0.04))
            if eff_y > card_rect.top + inner_pad + name_s.get_height() - 1:
                surf.blit(eff_s, (tx, eff_y))

    # Upgraded Clickable Special Boost Skill Card (bottom-right; coins NEVER spent!)
    bb_w = max(94, int(w * 0.19))
    bb_h = max(24, int(h * 0.082))
    bb_rect = pygame.Rect(w - bb_w - pad, h - bb_h - pad, bb_w, bb_h)
    ready = (not boost_active) and boost_charge >= boost_goal
    if boost_active:
        bg_col = (14, 52, 74)
        fill_col = (68, 232, 255)
        bdr_col = (255, 240, 120)
        fill_ratio = max(0.0, min(1.0, boost_ratio))
        title_txt = "TURBO!"
        sub_txt = "INVINCIBLE"
    elif ready:
        bg_col = (118, 72, 10)
        fill_col = (252, 208, 56)
        bdr_col = (255, 250, 190)
        fill_ratio = 1.0
        title_txt = f"BOOST [{boost_key_name}]"
        sub_txt = "READY - KEPT"
    else:
        bg_col = (18, 24, 38)
        fill_col = (72, 168, 224)
        bdr_col = theme.border
        fill_ratio = max(0.0, min(1.0, boost_charge / max(1, boost_goal)))
        title_txt = f"BOOST {boost_charge}/{boost_goal}"
        sub_txt = "COINS KEPT"

    pygame.draw.rect(surf, bg_col, bb_rect, border_radius=max(2, theme.radius))
    bar_pad = 3
    meter_h = max(4, int(bb_rect.height * 0.22))
    meter_rect = pygame.Rect(bb_rect.left + bar_pad, bb_rect.bottom - meter_h - bar_pad, bb_rect.width - bar_pad * 2, meter_h)
    pygame.draw.rect(surf, (12, 16, 26), meter_rect, border_radius=2)
    fw = int(meter_rect.width * fill_ratio)
    if fw > 0:
        pygame.draw.rect(surf, fill_col, (meter_rect.left, meter_rect.top, fw, meter_rect.height), border_radius=2)
    pygame.draw.rect(surf, bdr_col, bb_rect, 2 if (ready or boost_active) else 1, border_radius=max(2, theme.radius))
    b_txt_col = (255, 250, 220) if (ready or boost_active) else theme.text
    b_title_f = _get_hud_font(int(bb_h * 0.30), theme.pixel_font)
    b_sub_f = _get_hud_font(int(bb_h * 0.21), theme.pixel_font)
    bt_s = fit_text(b_title_f, title_txt, bb_rect.width - 10, theme.antialias, b_txt_col)
    top_pad = max(2, int(bb_h * 0.08))
    surf.blit(bt_s, bt_s.get_rect(midtop=(bb_rect.centerx, bb_rect.top + top_pad)))
    if bb_h >= 34:
        sub_s = fit_text(b_sub_f, sub_txt, bb_rect.width - 10, theme.antialias, (255, 232, 128) if ready else theme.muted)
        sub_y = meter_rect.top - sub_s.get_height() - max(1, int(bb_h * 0.05))
        if sub_y > bb_rect.top + top_pad + bt_s.get_height() - 1:
            surf.blit(sub_s, sub_s.get_rect(midtop=(bb_rect.centerx, sub_y)))

    # Visual sound indicator (accessibility)
    if opts.get("visual_sound_indicators", False) and sound_indicator:
        ind = font_sm.render(f"[{sound_indicator}]", theme.antialias, theme.accent)
        surf.blit(ind, ind.get_rect(midbottom=(w // 2, h - pad)))

    return bb_rect


def draw_danger_color(danger: float) -> Tuple[int, int, int]:
    if danger < 45.0:
        return settings.COLOR_DANGER_LOW
    if danger < 75.0:
        return settings.COLOR_DANGER_MID
    return settings.COLOR_DANGER_HIGH
