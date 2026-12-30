"""Minecraft skin loader, UV slicer, built-in skins, and side-view rig renderer.

Supports standard Minecraft Java Edition skins using only Python stdlib + pygame:
- Modern 64x64 skins (classic 4px arms and slim/Alex 3px arms)
- Legacy 64x32 skins (mirrors right arm/leg onto left arm/leg)
- Second overlay layer (hat, jacket, sleeves, pants) toggled on/off
- Built-in procedural skins: dora_mc, steve, alex, fox_hoodie
- Auto-discovered custom PNG skins dropped into ``assets/skins/``
"""
from __future__ import annotations

import math
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings

BUILTIN_SKIN_IDS: Tuple[str, ...] = ("dora_mc", "steve", "alex", "fox_hoodie")
BUILTIN_SKIN_LABELS: Dict[str, str] = {
    "dora_mc": "Dora MC",
    "steve": "Steve",
    "alex": "Alex (Slim)",
    "fox_hoodie": "Fox Hoodie",
}

RGBA = Tuple[int, int, int, int]
RectTuple = Tuple[int, int, int, int]


def _clamp_color(c: Tuple[int, ...], alpha: int = 255) -> RGBA:
    return (
        max(0, min(255, int(c[0]))),
        max(0, min(255, int(c[1]))),
        max(0, min(255, int(c[2]))),
        max(0, min(255, int(c[3]) if len(c) > 3 else alpha)),
    )


def _shade(color: RGBA, factor: float) -> RGBA:
    return (
        max(0, min(255, int(color[0] * factor))),
        max(0, min(255, int(color[1] * factor))),
        max(0, min(255, int(color[2] * factor))),
        color[3],
    )


def _fill_uv(surf: pygame.Surface, rect: RectTuple, color: Tuple[int, ...]) -> None:
    col = _clamp_color(color)
    pygame.draw.rect(surf, col, pygame.Rect(*rect))


def _set_px(surf: pygame.Surface, x: int, y: int, color: Tuple[int, ...]) -> None:
    if 0 <= x < surf.get_width() and 0 <= y < surf.get_height():
        surf.set_at((x, y), _clamp_color(color))


def _dither_box(
    surf: pygame.Surface,
    rect: RectTuple,
    base: Tuple[int, ...],
    alt: Tuple[int, ...],
    seed: int = 0,
) -> None:
    rx, ry, rw, rh = rect
    b = _clamp_color(base)
    a = _clamp_color(alt)
    for yy in range(ry, ry + rh):
        for xx in range(rx, rx + rw):
            if (xx * 7 + yy * 13 + seed) % 5 == 0:
                _set_px(surf, xx, yy, a)
            else:
                _set_px(surf, xx, yy, b)


def _make_base_skin() -> pygame.Surface:
    return pygame.Surface((64, 64), pygame.SRCALPHA)


def _paint_head_box(
    surf: pygame.Surface,
    skin: RGBA,
    skin_dark: RGBA,
    hair: RGBA,
    hair_hi: RGBA,
    eye_white: RGBA,
    eye_col: RGBA,
    mouth: RGBA,
    bangs_rows: int = 2,
    long_back: bool = True,
    cheek: Optional[RGBA] = None,
    beard: Optional[RGBA] = None,
) -> None:
    # Base skin on all faces
    _fill_uv(surf, (8, 0, 8, 8), hair)      # top
    _dither_box(surf, (8, 0, 8, 8), hair, hair_hi, seed=3)
    _fill_uv(surf, (16, 0, 8, 8), skin_dark)  # bottom
    _fill_uv(surf, (0, 8, 8, 8), skin)     # right
    _fill_uv(surf, (8, 8, 8, 8), skin)     # front
    _fill_uv(surf, (16, 8, 8, 8), skin)    # left
    _fill_uv(surf, (24, 8, 8, 8), hair)    # back
    _dither_box(surf, (24, 8, 8, 8), hair, hair_hi, seed=7)

    # Top bangs on front & side hair
    for r in range(bangs_rows):
        for x in range(8, 16):
            _set_px(surf, x, 8 + r, hair_hi if (x + r) % 3 == 0 else hair)
    # Tapered hair framing face
    _set_px(surf, 8, 8 + bangs_rows, hair)
    _set_px(surf, 15, 8 + bangs_rows, hair)

    # Side faces (right: 0..7, left: 16..23)
    side_rows = 6 if long_back else 4
    for y in range(8, 8 + side_rows):
        for x in range(0, 6):
            _set_px(surf, x, y, hair_hi if (x + y) % 4 == 0 else hair)
        for x in range(18, 24):
            _set_px(surf, x, y, hair_hi if (x + y) % 4 == 0 else hair)
    if long_back:
        # Bob curve framing ear
        for x in range(0, 5):
            _set_px(surf, x, 14, hair)
        for x in range(19, 24):
            _set_px(surf, x, 14, hair)
        _set_px(surf, 5, 10, hair)
        _set_px(surf, 18, 10, hair)

    # Eyes on front (row 12)
    _set_px(surf, 9, 12, eye_white)
    _set_px(surf, 10, 12, eye_col)
    _set_px(surf, 13, 12, eye_col)
    _set_px(surf, 14, 12, eye_white)
    # Eyebrows / lashes
    _set_px(surf, 9, 11, _shade(hair, 0.85))
    _set_px(surf, 10, 11, _shade(hair, 0.85))
    _set_px(surf, 13, 11, _shade(hair, 0.85))
    _set_px(surf, 14, 11, _shade(hair, 0.85))
    # Subtle side-view eye hint at far edge of right face for crisp profile reads
    _set_px(surf, 6, 12, eye_white)
    _set_px(surf, 7, 12, eye_col)
    _set_px(surf, 6, 11, _shade(hair, 0.85))
    _set_px(surf, 7, 11, _shade(hair, 0.85))
    # Matching left face edge
    _set_px(surf, 16, 12, eye_col)
    _set_px(surf, 17, 12, eye_white)

    # Nose shade & mouth
    _set_px(surf, 11, 13, skin_dark)
    _set_px(surf, 12, 13, skin_dark)
    _set_px(surf, 11, 14, mouth)
    _set_px(surf, 12, 14, mouth)
    if cheek is not None:
        _set_px(surf, 9, 13, cheek)
        _set_px(surf, 14, 13, cheek)
        _set_px(surf, 6, 13, cheek)
    if beard is not None:
        for x in range(10, 14):
            _set_px(surf, x, 14, beard)
        _set_px(surf, 10, 15, beard)
        _set_px(surf, 11, 15, beard)
        _set_px(surf, 12, 15, beard)
        _set_px(surf, 13, 15, beard)
        _set_px(surf, 11, 14, mouth)
        _set_px(surf, 12, 14, mouth)


def _build_dora_mc_skin() -> pygame.Surface:
    """Authentic 64x64 Minecraft skin for Dora (pink shirt, orange shorts, purple backpack)."""
    s = _make_base_skin()
    skin = (244, 198, 158, 255)
    skin_d = (218, 164, 124, 255)
    hair = (82, 44, 26, 255)
    hair_hi = (126, 74, 42, 255)
    shirt = (238, 86, 148, 255)
    shirt_d = (194, 56, 114, 255)
    shorts = (248, 148, 48, 255)
    shorts_d = (206, 112, 28, 255)
    bag = (146, 82, 212, 255)
    bag_d = (106, 52, 164, 255)
    bag_flap = (182, 120, 238, 255)
    gold = (248, 212, 68, 255)
    sock = (248, 248, 244, 255)
    shoe = (224, 54, 68, 255)
    shoe_d = (172, 34, 48, 255)
    cheek = (244, 144, 144, 255)

    _paint_head_box(
        s, skin, skin_d, hair, hair_hi,
        (250, 250, 250, 255), (62, 36, 22, 255), (176, 74, 78, 255),
        bangs_rows=2, long_back=True, cheek=cheek,
    )
    # Hat overlay: fluffy bob volume + subtle bangs
    for x in range(40, 48):
        _set_px(s, x, 8, hair_hi if x % 2 == 0 else hair)
    _set_px(s, 40, 9, hair)
    _set_px(s, 47, 9, hair)
    # Side bob tips on hat overlay (right 32..39, left 48..55)
    for y in range(10, 15):
        _set_px(s, 32, y, hair)
        _set_px(s, 33, y, hair_hi if y == 11 else hair)
        _set_px(s, 54, y, hair_hi if y == 11 else hair)
        _set_px(s, 55, y, hair)
    # Back bob volume (56..63)
    _fill_uv(s, (56, 13, 8, 2), hair)
    _fill_uv(s, (56, 14, 8, 1), hair_hi)

    # Torso: pink tee + orange waistband
    _fill_uv(s, (20, 16, 8, 4), shirt)
    _fill_uv(s, (28, 16, 8, 4), shorts_d)
    _dither_box(s, (16, 20, 4, 10), shirt, shirt_d, seed=1)   # right side
    _dither_box(s, (20, 20, 8, 10), shirt, shirt_d, seed=2)   # front
    _dither_box(s, (28, 20, 4, 10), shirt, shirt_d, seed=3)   # left side
    _dither_box(s, (32, 20, 8, 10), shirt, shirt_d, seed=4)   # back
    # Collar cutout
    _fill_uv(s, (22, 20, 4, 1), skin)
    _fill_uv(s, (23, 21, 2, 1), skin_d)
    # Orange shorts waist
    _fill_uv(s, (16, 30, 24, 2), shorts)
    _fill_uv(s, (16, 31, 24, 1), shorts_d)
    # Purple backpack straps on front & side
    for y in range(20, 28):
        _set_px(s, 20, y, bag)
        _set_px(s, 27, y, bag)
        _set_px(s, 17, y, bag_flap)
        _set_px(s, 30, y, bag_flap)
    # Jacket overlay: purple backpack on back!
    _fill_uv(s, (33, 21, 6, 8), bag)
    _fill_uv(s, (33, 21, 6, 3), bag_flap)
    _fill_uv(s, (32, 22, 1, 6), bag_d)
    _fill_uv(s, (39, 22, 1, 6), bag_d)
    _fill_uv(s, (35, 24, 2, 1), gold)  # buckle
    _fill_uv(s, (33, 28, 6, 1), bag_d)
    # Rolled yellow Map peeking from side of jacket overlay
    _set_px(s, 16, 22, (248, 224, 118, 255))
    _set_px(s, 16, 23, (230, 194, 72, 255))
    _set_px(s, 16, 24, (248, 224, 118, 255))

    # Right Arm (40..55, 16..31) — classic 4px
    _fill_uv(s, (44, 16, 4, 4), shirt)
    _fill_uv(s, (48, 16, 4, 4), skin_d)
    _fill_uv(s, (40, 20, 16, 4), shirt)
    _fill_uv(s, (40, 23, 16, 1), shirt_d)
    _fill_uv(s, (40, 24, 16, 8), skin)
    _fill_uv(s, (40, 31, 16, 1), skin_d)
    # Left Arm (32..47, 48..63)
    _fill_uv(s, (36, 48, 4, 4), shirt)
    _fill_uv(s, (40, 48, 4, 4), skin_d)
    _fill_uv(s, (32, 52, 16, 4), shirt)
    _fill_uv(s, (32, 55, 16, 1), shirt_d)
    _fill_uv(s, (32, 56, 16, 8), skin)
    _fill_uv(s, (32, 63, 16, 1), skin_d)

    # Legs (Right: 0..15, 16..31; Left: 16..31, 48..63)
    for ox, oy in ((0, 16), (16, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), shorts)
        _fill_uv(s, (ox + 8, oy, 4, 4), shoe_d)
        _dither_box(s, (ox, oy + 4, 16, 4), shorts, shorts_d, seed=5)
        _fill_uv(s, (ox, oy + 8, 16, 4), skin)
        _fill_uv(s, (ox, oy + 12, 16, 2), sock)
        _fill_uv(s, (ox, oy + 14, 16, 1), shoe)
        _fill_uv(s, (ox, oy + 15, 16, 1), sock)  # crisp white sole
        # Red toe stripe on right/front/left
        _fill_uv(s, (ox + 4, oy + 13, 4, 1), shoe)
        _set_px(s, ox + 3, oy + 13, shoe)
        _set_px(s, ox + 8, oy + 13, shoe)
    return s


def _build_steve_skin() -> pygame.Surface:
    """Classic 64x64 Steve Minecraft skin."""
    s = _make_base_skin()
    skin = (196, 146, 112, 255)
    skin_d = (168, 116, 84, 255)
    hair = (68, 44, 28, 255)
    hair_hi = (92, 62, 38, 255)
    shirt = (42, 166, 182, 255)
    shirt_d = (28, 134, 148, 255)
    jeans = (64, 68, 142, 255)
    jeans_d = (48, 50, 114, 255)
    shoe = (104, 104, 112, 255)
    shoe_d = (72, 72, 80, 255)

    _paint_head_box(
        s, skin, skin_d, hair, hair_hi,
        (244, 244, 244, 255), (72, 64, 168, 255), (124, 72, 54, 255),
        bangs_rows=2, long_back=False, beard=(82, 52, 34, 255),
    )
    # Torso
    _fill_uv(s, (20, 16, 8, 4), shirt)
    _dither_box(s, (16, 20, 24, 12), shirt, shirt_d, seed=11)
    _fill_uv(s, (22, 20, 4, 1), skin)
    _fill_uv(s, (23, 21, 2, 1), skin_d)
    # Tucked hem
    _fill_uv(s, (16, 30, 24, 2), jeans_d)
    _fill_uv(s, (18, 30, 6, 1), shirt)

    # Arms (classic 4px)
    for ox, oy in ((40, 16), (32, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), shirt)
        _fill_uv(s, (ox + 8, oy, 4, 4), skin_d)
        _dither_box(s, (ox, oy + 4, 16, 4), shirt, shirt_d, seed=12)
        _dither_box(s, (ox, oy + 8, 16, 8), skin, skin_d, seed=13)

    # Legs
    for ox, oy in ((0, 16), (16, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), jeans)
        _fill_uv(s, (ox + 8, oy, 4, 4), shoe_d)
        _dither_box(s, (ox, oy + 4, 16, 10), jeans, jeans_d, seed=14)
        _fill_uv(s, (ox, oy + 14, 16, 2), shoe)
        _fill_uv(s, (ox, oy + 15, 16, 1), shoe_d)
    return s


def _build_alex_skin() -> pygame.Surface:
    """Classic 64x64 Alex slim-arm (3px) Minecraft skin."""
    s = _make_base_skin()
    skin = (242, 202, 174, 255)
    skin_d = (214, 168, 138, 255)
    hair = (214, 118, 42, 255)
    hair_hi = (238, 152, 68, 255)
    tunic = (116, 164, 72, 255)
    tunic_d = (86, 128, 52, 255)
    belt = (108, 74, 44, 255)
    pants = (122, 92, 66, 255)
    pants_d = (92, 68, 48, 255)
    boot = (132, 134, 138, 255)
    boot_d = (88, 90, 96, 255)

    _paint_head_box(
        s, skin, skin_d, hair, hair_hi,
        (246, 246, 246, 255), (68, 132, 58, 255), (178, 106, 98, 255),
        bangs_rows=2, long_back=True,
    )
    # Torso
    _fill_uv(s, (20, 16, 8, 4), tunic)
    _dither_box(s, (16, 20, 24, 12), tunic, tunic_d, seed=21)
    _fill_uv(s, (21, 20, 6, 1), skin)
    _fill_uv(s, (22, 21, 4, 1), skin_d)
    _fill_uv(s, (16, 29, 24, 2), belt)
    _fill_uv(s, (23, 29, 2, 2), (186, 178, 154, 255))
    # Ponytail hint on jacket overlay back
    _fill_uv(s, (33, 20, 2, 8), hair)
    _fill_uv(s, (33, 22, 2, 3), hair_hi)

    # Slim 3px arms: front width 3, back width 3 -> cols 54,55 stay TRANSPARENT!
    for ox, oy in ((40, 16), (32, 48)):
        _fill_uv(s, (ox + 4, oy, 3, 4), tunic)
        _fill_uv(s, (ox + 7, oy, 3, 4), skin_d)
        _dither_box(s, (ox, oy + 4, 14, 4), tunic, tunic_d, seed=22)
        _dither_box(s, (ox, oy + 8, 14, 8), skin, skin_d, seed=23)

    # Legs
    for ox, oy in ((0, 16), (16, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), pants)
        _fill_uv(s, (ox + 8, oy, 4, 4), boot_d)
        _dither_box(s, (ox, oy + 4, 16, 10), pants, pants_d, seed=24)
        _fill_uv(s, (ox, oy + 14, 16, 2), boot)
        _fill_uv(s, (ox, oy + 15, 16, 1), boot_d)
    return s


def _build_fox_hoodie_skin() -> pygame.Surface:
    """Playful 64x64 fox-hoodie explorer skin with ears on the overlay layer."""
    s = _make_base_skin()
    skin = (244, 204, 168, 255)
    skin_d = (212, 166, 130, 255)
    fur = (228, 104, 38, 255)
    fur_d = (176, 68, 24, 255)
    cream = (250, 238, 212, 255)
    dark = (42, 34, 48, 255)
    dark_hi = (66, 56, 76, 255)
    amber = (248, 198, 48, 255)
    cheek = (246, 152, 138, 255)

    _paint_head_box(
        s, skin, skin_d, fur, fur_d,
        (250, 250, 250, 255), (54, 134, 96, 255), (174, 82, 76, 255),
        bangs_rows=2, long_back=True, cheek=cheek,
    )
    # Hood rim & fox ears on hat overlay
    _fill_uv(s, (40, 0, 8, 8), fur)
    _fill_uv(s, (40, 8, 8, 2), fur)
    _fill_uv(s, (40, 8, 2, 1), cream)
    _fill_uv(s, (46, 8, 2, 1), cream)
    _set_px(s, 42, 8, dark)
    _set_px(s, 45, 8, dark)
    # Side hood trim + ear tips
    _fill_uv(s, (32, 8, 6, 6), fur)
    _fill_uv(s, (33, 9, 2, 2), cream)
    _fill_uv(s, (50, 8, 6, 6), fur)
    _fill_uv(s, (53, 9, 2, 2), cream)
    _fill_uv(s, (56, 8, 8, 6), fur_d)
    _set_px(s, 58, 9, cream)
    _set_px(s, 61, 9, cream)

    # Fox hoodie torso
    _fill_uv(s, (20, 16, 8, 4), fur)
    _dither_box(s, (16, 20, 24, 12), fur, fur_d, seed=31)
    _fill_uv(s, (22, 22, 4, 10), cream)  # cream hoodie belly
    _fill_uv(s, (23, 21, 2, 1), skin)
    _set_px(s, 21, 21, amber)
    _set_px(s, 26, 21, amber)
    # Tail stripe painted on jacket overlay back
    _fill_uv(s, (35, 26, 2, 6), fur)
    _fill_uv(s, (35, 30, 2, 2), cream)

    # Arms (classic 4px)
    for ox, oy in ((40, 16), (32, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), fur)
        _fill_uv(s, (ox + 8, oy, 4, 4), dark)
        _dither_box(s, (ox, oy + 4, 16, 7), fur, fur_d, seed=32)
        _fill_uv(s, (ox, oy + 11, 16, 2), dark)
        _fill_uv(s, (ox, oy + 13, 16, 3), skin)

    # Legs
    for ox, oy in ((0, 16), (16, 48)):
        _fill_uv(s, (ox + 4, oy, 4, 4), dark)
        _fill_uv(s, (ox + 8, oy, 4, 4), fur_d)
        _dither_box(s, (ox, oy + 4, 16, 9), dark, dark_hi, seed=33)
        _fill_uv(s, (ox, oy + 13, 16, 2), fur)
        _fill_uv(s, (ox, oy + 15, 16, 1), cream)
    return s


def build_builtin_skin(skin_id: str) -> pygame.Surface:
    """Return a freshly generated 64x64 RGBA Minecraft skin Surface."""
    if skin_id == "steve":
        return _build_steve_skin()
    if skin_id == "alex":
        return _build_alex_skin()
    if skin_id == "fox_hoodie":
        return _build_fox_hoodie_skin()
    return _build_dora_mc_skin()


def _safe_subsurface(surf: pygame.Surface, rect: RectTuple) -> pygame.Surface:
    out = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    out.blit(surf, (0, 0), area=pygame.Rect(*rect))
    return out


def _has_visible_pixels(surf: pygame.Surface) -> bool:
    w, h = surf.get_size()
    for y in range(h):
        for x in range(w):
            if surf.get_at((x, y))[3] > 0:
                return True
    return False


def _tint_surface(surf: pygame.Surface, factor: float) -> pygame.Surface:
    """Return a copy darkened/brightened via multiplicative blend preserving alpha."""
    out = surf.copy()
    v = max(0, min(255, int(255 * factor)))
    out.fill((v, v, v, 255), special_flags=pygame.BLEND_RGBA_MULT)
    return out


def _composite_with_overlay(
    base: pygame.Surface, overlay: Optional[pygame.Surface], show_overlay: bool
) -> pygame.Surface:
    out = base.copy()
    if show_overlay and overlay is not None:
        out.blit(overlay, (0, 0))
    return out


def _flash_white(surf: pygame.Surface) -> pygame.Surface:
    out = surf.copy()
    out.fill((255, 255, 255, 150), special_flags=pygame.BLEND_RGB_ADD)
    return out


def is_valid_skin_surface(surf: Optional[pygame.Surface]) -> bool:
    """Validate Minecraft skin dimensions (64x64 modern or 64x32 legacy)."""
    if surf is None:
        return False
    w, h = surf.get_size()
    return (w == 64 and h == 64) or (w == 64 and h == 32)


def detect_arm_model(surf: pygame.Surface) -> str:
    """Auto-detect 'slim' (Alex 3px) vs 'classic' (Steve 4px) arm width."""
    if surf.get_height() != 64 or surf.get_width() != 64:
        return "classic"
    # Columns 54..55 across right-arm rows 20..31 are transparent on slim skins
    for y in range(20, 32):
        for x in (54, 55):
            if surf.get_at((x, y))[3] > 16:
                return "classic"
    return "slim"


@dataclass
class MinecraftSkinParts:
    """Sliced side- and front-view textures extracted from a Minecraft skin."""

    skin_id: str
    arm_model: str  # "classic" or "slim"
    is_legacy: bool
    # Head
    head_side: pygame.Surface
    head_front: pygame.Surface
    head_hat_side: Optional[pygame.Surface]
    head_hat_front: Optional[pygame.Surface]
    # Body
    body_side: pygame.Surface
    body_front: pygame.Surface
    body_ov_side: Optional[pygame.Surface]
    body_ov_front: Optional[pygame.Surface]
    # Arms
    r_arm_side: pygame.Surface
    r_arm_front: pygame.Surface
    r_arm_ov_side: Optional[pygame.Surface]
    r_arm_ov_front: Optional[pygame.Surface]
    l_arm_side: pygame.Surface
    l_arm_front: pygame.Surface
    l_arm_ov_side: Optional[pygame.Surface]
    l_arm_ov_front: Optional[pygame.Surface]
    # Legs
    r_leg_side: pygame.Surface
    r_leg_front: pygame.Surface
    r_leg_ov_side: Optional[pygame.Surface]
    r_leg_ov_front: Optional[pygame.Surface]
    l_leg_side: pygame.Surface
    l_leg_front: pygame.Surface
    l_leg_ov_side: Optional[pygame.Surface]
    l_leg_ov_front: Optional[pygame.Surface]


def extract_skin_parts(
    surf: pygame.Surface,
    skin_id: str = "custom",
    arm_model: str = "auto",
) -> MinecraftSkinParts:
    """Slice a 64x64 or 64x32 Minecraft skin Surface into articulated limb textures."""
    is_legacy = surf.get_height() == 32
    resolved_arm = detect_arm_model(surf) if arm_model == "auto" else arm_model
    if resolved_arm not in ("classic", "slim"):
        resolved_arm = "classic"
    if is_legacy:
        resolved_arm = "classic"
    aw = 3 if resolved_arm == "slim" else 4

    def opt(rect: RectTuple) -> Optional[pygame.Surface]:
        if is_legacy and rect[1] >= 32:
            return None
        sub = _safe_subsurface(surf, rect)
        return sub if _has_visible_pixels(sub) else None

    # Head faces (character faces right => viewer sees right face + front edge)
    head_side = _safe_subsurface(surf, (0, 8, 8, 8))
    head_front = _safe_subsurface(surf, (8, 8, 8, 8))
    head_hat_side = opt((32, 8, 8, 8))
    head_hat_front = opt((40, 8, 8, 8))

    # Torso
    body_side = _safe_subsurface(surf, (16, 20, 4, 12))
    body_front = _safe_subsurface(surf, (20, 20, 8, 12))
    body_ov_side = opt((16, 36, 4, 12))
    body_ov_front = opt((20, 36, 8, 12))

    # Right Arm
    r_arm_side = _safe_subsurface(surf, (40, 20, 4, 12))
    r_arm_front = _safe_subsurface(surf, (44, 20, aw, 12))
    r_arm_ov_side = opt((40, 36, 4, 12))
    r_arm_ov_front = opt((44, 36, aw, 12))

    # Left Arm (mirrored from Right Arm on legacy 64x32)
    if is_legacy:
        l_arm_side = pygame.transform.flip(r_arm_side, True, False)
        l_arm_front = pygame.transform.flip(r_arm_front, True, False)
        l_arm_ov_side = None
        l_arm_ov_front = None
    else:
        l_arm_side = _safe_subsurface(surf, (32, 52, 4, 12))
        l_arm_front = _safe_subsurface(surf, (36, 52, aw, 12))
        l_arm_ov_side = opt((48, 52, 4, 12))
        l_arm_ov_front = opt((52, 52, aw, 12))

    # Right Leg
    r_leg_side = _safe_subsurface(surf, (0, 20, 4, 12))
    r_leg_front = _safe_subsurface(surf, (4, 20, 4, 12))
    r_leg_ov_side = opt((0, 36, 4, 12))
    r_leg_ov_front = opt((4, 36, 4, 12))

    # Left Leg (mirrored from Right Leg on legacy 64x32)
    if is_legacy:
        l_leg_side = pygame.transform.flip(r_leg_side, True, False)
        l_leg_front = pygame.transform.flip(r_leg_front, True, False)
        l_leg_ov_side = None
        l_leg_ov_front = None
    else:
        l_leg_side = _safe_subsurface(surf, (16, 52, 4, 12))
        l_leg_front = _safe_subsurface(surf, (20, 52, 4, 12))
        l_leg_ov_side = opt((0, 52, 4, 12))
        l_leg_ov_front = opt((4, 52, 4, 12))

    return MinecraftSkinParts(
        skin_id=skin_id,
        arm_model=resolved_arm,
        is_legacy=is_legacy,
        head_side=head_side,
        head_front=head_front,
        head_hat_side=head_hat_side,
        head_hat_front=head_hat_front,
        body_side=body_side,
        body_front=body_front,
        body_ov_side=body_ov_side,
        body_ov_front=body_ov_front,
        r_arm_side=r_arm_side,
        r_arm_front=r_arm_front,
        r_arm_ov_side=r_arm_ov_side,
        r_arm_ov_front=r_arm_ov_front,
        l_arm_side=l_arm_side,
        l_arm_front=l_arm_front,
        l_arm_ov_side=l_arm_ov_side,
        l_arm_ov_front=l_arm_ov_front,
        r_leg_side=r_leg_side,
        r_leg_front=r_leg_front,
        r_leg_ov_side=r_leg_ov_side,
        r_leg_ov_front=r_leg_ov_front,
        l_leg_side=l_leg_side,
        l_leg_front=l_leg_front,
        l_leg_ov_side=l_leg_ov_side,
        l_leg_ov_front=l_leg_ov_front,
    )


def _compose_25d_box(
    side_surf: pygame.Surface,
    front_surf: pygame.Surface,
    side_ov: Optional[pygame.Surface],
    front_ov: Optional[pygame.Surface],
    show_overlay: bool,
    side_w: int,
    h: int,
    front_w: int,
    tint: float = 1.0,
    overlay_pad: int = 0,
) -> pygame.Surface:
    """Build a crisp 2.5D side-view box showing the side face + slight front sliver."""
    pad = overlay_pad if (show_overlay and (side_ov is not None or front_ov is not None)) else 0
    total_w = side_w + front_w + pad * 2
    total_h = h + pad * 2
    out = pygame.Surface((max(1, total_w), max(1, total_h)), pygame.SRCALPHA)

    s_img = pygame.transform.scale(side_surf, (side_w, h))
    f_img = pygame.transform.scale(front_surf, (max(1, front_w), h))
    f_img = _tint_surface(f_img, 0.92)  # subtle 3/4 shading plane contrast
    if tint < 0.999:
        s_img = _tint_surface(s_img, tint)
        f_img = _tint_surface(f_img, tint)
    out.blit(s_img, (pad, pad))
    if front_w > 0:
        out.blit(f_img, (pad + side_w, pad))
        # Subtle 3/4 edge highlight along the front corner ridge for crisp Minecraft voxel depth
        seam_x = pad + side_w
        seam_surf = pygame.Surface((1, max(1, h)), pygame.SRCALPHA)
        seam_surf.fill((255, 255, 255, 42 if tint >= 0.95 else 20))
        out.blit(seam_surf, (seam_x, pad))
    # Soft bottom shade bevel to anchor limb ends
    if h >= 4:
        bevel_w = max(1, side_w + max(0, front_w))
        bevel_surf = pygame.Surface((bevel_w, 1), pygame.SRCALPHA)
        bevel_surf.fill((0, 0, 0, 38))
        out.blit(bevel_surf, (pad, pad + h - 1))

    if show_overlay:
        ov_sw = side_w + pad * 2
        ov_fw = front_w + (pad if front_w > 0 else 0)
        ov_h = h + pad * 2
        if side_ov is not None:
            os_img = pygame.transform.scale(side_ov, (ov_sw, ov_h))
            if tint < 0.999:
                os_img = _tint_surface(os_img, tint)
            out.blit(os_img, (0, 0))
        if front_ov is not None and front_w > 0:
            of_img = pygame.transform.scale(front_ov, (max(1, ov_fw), ov_h))
            of_img = _tint_surface(of_img, 0.92 * tint)
            out.blit(of_img, (ov_sw - pad, 0))
    return out


def _blit_pivoted(
    dest: pygame.Surface,
    part: pygame.Surface,
    pivot_on_dest: Tuple[float, float],
    pivot_local: Tuple[float, float],
    angle_deg: float,
) -> None:
    """Blit `part` rotated around `pivot_local` anchored at `pivot_on_dest`."""
    if abs(angle_deg) < 0.5:
        dest.blit(part, (int(pivot_on_dest[0] - pivot_local[0]), int(pivot_on_dest[1] - pivot_local[1])))
        return
    w, h = part.get_size()
    # Vector from image center to pivot_local
    cx, cy = w * 0.5, h * 0.5
    vx, vy = pivot_local[0] - cx, pivot_local[1] - cy
    rotated = pygame.transform.rotate(part, angle_deg)
    rad = math.radians(-angle_deg)
    rvx = vx * math.cos(rad) - vy * math.sin(rad)
    rvy = vx * math.sin(rad) + vy * math.cos(rad)
    rcx, rcy = rotated.get_width() * 0.5, rotated.get_height() * 0.5
    dest.blit(rotated, (int(pivot_on_dest[0] - rcx - rvx), int(pivot_on_dest[1] - rcy - rvy)))


def _pose_angles(state: str, frame_idx: int) -> Tuple[float, float, float, float, float, float, float]:
    """Return (body_deg, head_deg, f_arm_deg, b_arm_deg, f_leg_deg, b_leg_deg, bob_px)."""
    if state == "RUN":
        phase = (frame_idx % 6) * (math.tau / 6.0)
        swing = math.sin(phase) * 44.0
        bob = abs(math.cos(phase)) * 1.6
        return (-8.0, 5.0, swing, -swing, -swing * 0.92, swing * 0.92, bob)
    if state == "JUMP":
        if frame_idx == 0:
            return (-10.0, 10.0, 52.0, -34.0, -32.0, 26.0, 0.8)
        return (-6.0, 6.0, 74.0, 52.0, -24.0, 18.0, 0.0)
    if state == "FALL":
        return (4.0, -8.0, 110.0, 88.0, 20.0, -18.0, 0.0)
    if state == "SLIDE":
        # Lean far back, legs kicked forward under low hazards
        return (66.0, -38.0, -45.0, -68.0, 82.0, 70.0, -8.2)
    if state == "HIT":
        lean = 22.0 if frame_idx % 2 == 0 else 16.0
        return (lean, -12.0, 65.0, -55.0, -18.0, 28.0, -0.5)
    if state == "LAND":
        if frame_idx == 0:
            return (-16.0, 10.0, 32.0, -26.0, -22.0, 22.0, -2.4)
        return (-10.0, 6.0, 18.0, -14.0, -10.0, 10.0, -1.0)
    return (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)


def render_minecraft_player_surface(
    parts: MinecraftSkinParts,
    state: str,
    frame_idx: int,
    scale: float = 1.0,
    show_overlay: bool = True,
    hit_flash: bool = False,
) -> pygame.Surface:
    """Render an articulated side-view Minecraft character sprite onto a tight Surface.

    Logical base height is ~25 px at ``scale=1.0`` to align tightly with Dora's hitbox.
    """
    unit = max(0.55, 0.80 * scale)  # 32 MC px * 0.80 ~= 25.6 logical px
    pad = max(1, int(round(0.45 * unit))) if show_overlay else 0

    head_w = max(4, int(round(8 * unit)))
    head_h = max(4, int(round(8 * unit)))
    head_fw = max(1, int(round(2.4 * unit)))
    body_w = max(3, int(round(4 * unit)))
    body_h = max(5, int(round(11.5 * unit)))
    body_fw = max(1, int(round(2.0 * unit)))
    arm_scale = 0.82 if parts.arm_model == "slim" else 1.0
    arm_w = max(2, int(round(3.8 * unit * arm_scale)))
    arm_h = max(5, int(round(11.0 * unit)))
    arm_fw = max(1, int(round(1.4 * unit * arm_scale)))
    leg_w = max(2, int(round(3.9 * unit)))
    leg_h = max(5, int(round(11.0 * unit)))
    leg_fw = max(1, int(round(1.4 * unit)))

    # Compose 2.5D part textures (far limbs slightly darkened for clear silhouette depth)
    b_arm = _compose_25d_box(
        parts.l_arm_side, parts.l_arm_front, parts.l_arm_ov_side, parts.l_arm_ov_front,
        show_overlay, arm_w, arm_h, arm_fw, tint=0.78, overlay_pad=pad,
    )
    b_leg = _compose_25d_box(
        parts.l_leg_side, parts.l_leg_front, parts.l_leg_ov_side, parts.l_leg_ov_front,
        show_overlay, leg_w, leg_h, leg_fw, tint=0.78, overlay_pad=pad,
    )
    torso = _compose_25d_box(
        parts.body_side, parts.body_front, parts.body_ov_side, parts.body_ov_front,
        show_overlay, body_w, body_h, body_fw, tint=1.0, overlay_pad=pad,
    )
    head = _compose_25d_box(
        parts.head_side, parts.head_front, parts.head_hat_side, parts.head_hat_front,
        show_overlay, head_w, head_h, head_fw, tint=1.0, overlay_pad=pad,
    )
    f_leg = _compose_25d_box(
        parts.r_leg_side, parts.r_leg_front, parts.r_leg_ov_side, parts.r_leg_ov_front,
        show_overlay, leg_w, leg_h, leg_fw, tint=1.0, overlay_pad=pad,
    )
    f_arm = _compose_25d_box(
        parts.r_arm_side, parts.r_arm_front, parts.r_arm_ov_side, parts.r_arm_ov_front,
        show_overlay, arm_w, arm_h, arm_fw, tint=1.0, overlay_pad=pad,
    )

    body_deg, head_deg, f_arm_deg, b_arm_deg, f_leg_deg, b_leg_deg, bob = _pose_angles(state, frame_idx)

    # Canvas sized comfortably so limbs never clip during run/jump/slide rotations
    cw = max(24, int(round(32 * unit)))
    ch = max(26, int(round(36 * unit)))
    canvas = pygame.Surface((cw, ch), pygame.SRCALPHA)

    anchor_x = cw * 0.48
    ground_y = ch - max(1, int(round(1.0 * unit)))
    hip_y = ground_y - leg_h - bob * unit
    torso_rad = math.radians(-body_deg)
    shoulder_dx = math.sin(torso_rad) * (body_h * 0.85)
    shoulder_dy = -math.cos(torso_rad) * (body_h * 0.85)
    neck_dx = math.sin(torso_rad) * body_h
    neck_dy = -math.cos(torso_rad) * body_h
    shoulder_x = anchor_x + shoulder_dx
    shoulder_y = hip_y + shoulder_dy
    neck_x = anchor_x + neck_dx
    neck_y = hip_y + neck_dy

    if state == "SLIDE":
        # Anchor torso low near ground so visual silhouette sits cleanly inside slide hitbox
        hip_y = ground_y - max(2.0, 3.2 * unit)
        shoulder_x = anchor_x + shoulder_dx
        shoulder_y = hip_y + shoulder_dy
        neck_x = anchor_x + neck_dx
        neck_y = hip_y + neck_dy

    # Painter's order: optional skin accessory (back) -> back arm -> back leg -> torso -> head -> front leg -> front arm
    if parts.skin_id == "fox_hoodie" and state != "SLIDE":
        # Swaying fluffy 3D fox tail behind hoodie torso
        t_phase = (frame_idx % 6) * (math.tau / 6.0)
        t_sway = math.sin(t_phase) * 2.2 * unit
        tx0 = anchor_x - 1.2 * unit
        ty0 = hip_y - 1.2 * unit
        tail_pts = [
            (int(tx0), int(ty0)),
            (int(tx0 - 4.8 * unit), int(ty0 - 1.2 * unit + t_sway * 0.6)),
            (int(tx0 - 7.8 * unit), int(ty0 + 0.8 * unit + t_sway)),
            (int(tx0 - 6.8 * unit), int(ty0 + 3.2 * unit + t_sway)),
            (int(tx0 - 2.6 * unit), int(ty0 + 2.4 * unit)),
        ]
        tip_pts = [
            (int(tx0 - 5.4 * unit), int(ty0 - 0.6 * unit + t_sway * 0.7)),
            (int(tx0 - 7.8 * unit), int(ty0 + 0.8 * unit + t_sway)),
            (int(tx0 - 6.8 * unit), int(ty0 + 3.2 * unit + t_sway)),
            (int(tx0 - 5.0 * unit), int(ty0 + 2.2 * unit + t_sway * 0.6)),
        ]
        pygame.draw.polygon(canvas, (226, 98, 34), tail_pts)
        pygame.draw.polygon(canvas, (250, 236, 204), tip_pts)
        pygame.draw.polygon(canvas, (28, 16, 18), tail_pts, max(1, int(round(0.65 * unit))))
    elif parts.skin_id == "dora_mc" and state != "SLIDE":
        # Sculpted 3D purple backpack with rolled Map & gold buckle
        bx = int(anchor_x - body_w * 0.92 - 2.4 * unit)
        by = int(shoulder_y + 0.6 * unit)
        bw_p = max(3, int(round(3.8 * unit)))
        bh_p = max(5, int(round(6.6 * unit)))
        # Rolled yellow map peeking out top
        map_r = pygame.Rect(bx + max(1, bw_p // 4), by - max(2, int(round(1.6 * unit))), max(2, bw_p // 2), max(2, int(round(2.4 * unit))))
        pygame.draw.rect(canvas, (250, 224, 114), map_r, border_radius=1)
        pygame.draw.rect(canvas, (30, 18, 28), map_r, 1, border_radius=1)
        bag_r = pygame.Rect(bx, by, bw_p, bh_p)
        pygame.draw.rect(canvas, (148, 82, 214), bag_r, border_radius=max(1, int(round(0.9 * unit))))
        pygame.draw.rect(canvas, (186, 126, 240), pygame.Rect(bx, by, bw_p, max(2, bh_p // 2 - 1)), border_radius=max(1, int(round(0.8 * unit))))
        pygame.draw.rect(canvas, (250, 216, 74), pygame.Rect(bx + max(1, bw_p // 3), by + bh_p // 2 - 1, max(1, bw_p // 3), max(1, int(round(1.1 * unit)))))
        pygame.draw.rect(canvas, (28, 16, 28), bag_r, 1, border_radius=max(1, int(round(0.9 * unit))))

    _blit_pivoted(
        canvas, b_arm,
        (shoulder_x - 0.8 * unit, shoulder_y),
        (b_arm.get_width() * 0.42, max(1.0, 1.8 * unit)),
        b_arm_deg,
    )
    _blit_pivoted(
        canvas, b_leg,
        (anchor_x - 0.5 * unit, hip_y),
        (b_leg.get_width() * 0.42, max(1.0, 1.0 * unit)),
        b_leg_deg,
    )
    _blit_pivoted(
        canvas, torso,
        (anchor_x, hip_y),
        (torso.get_width() * 0.44, torso.get_height() - max(1.0, pad)),
        body_deg,
    )
    _blit_pivoted(
        canvas, head,
        (neck_x, neck_y),
        (head.get_width() * 0.42, head.get_height() - max(1.0, pad * 0.8)),
        head_deg + body_deg * 0.35,
    )
    # 3D fox ears sitting atop the fox_hoodie head
    if parts.skin_id == "fox_hoodie" and state != "SLIDE":
        ht_rad = math.radians(-(head_deg + body_deg * 0.35))
        top_x = neck_x + math.sin(ht_rad) * (head_h * 0.92)
        top_y = neck_y - math.cos(ht_rad) * (head_h * 0.92)
        ear_h = max(3.0, 3.6 * unit)
        for ex_off, col_outer in ((1.8 * unit, (176, 68, 22)), (-1.6 * unit, (226, 98, 34))):
            ear_pts = [
                (int(top_x + ex_off - 1.5 * unit), int(top_y + 0.8 * unit)),
                (int(top_x + ex_off - 0.6 * unit), int(top_y - ear_h)),
                (int(top_x + ex_off + 1.5 * unit), int(top_y + 0.6 * unit)),
            ]
            pygame.draw.polygon(canvas, col_outer, ear_pts)
            inner_pts = [
                (int(top_x + ex_off - 0.8 * unit), int(top_y + 0.4 * unit)),
                (int(top_x + ex_off - 0.4 * unit), int(top_y - ear_h * 0.68)),
                (int(top_x + ex_off + 0.6 * unit), int(top_y + 0.3 * unit)),
            ]
            pygame.draw.polygon(canvas, (250, 236, 204), inner_pts)
            pygame.draw.polygon(canvas, (28, 16, 18), ear_pts, 1)
    _blit_pivoted(
        canvas, f_leg,
        (anchor_x + 0.4 * unit, hip_y),
        (f_leg.get_width() * 0.44, max(1.0, 1.0 * unit)),
        f_leg_deg,
    )
    _blit_pivoted(
        canvas, f_arm,
        (shoulder_x + 0.5 * unit, shoulder_y),
        (f_arm.get_width() * 0.44, max(1.0, 1.8 * unit)),
        f_arm_deg,
    )

    if hit_flash:
        canvas = _flash_white(canvas)
    else:
        # Subtle crisp dark silhouette outline so Minecraft skins pop over any biome
        mask = pygame.mask.from_surface(canvas, threshold=40)
        if mask.count() > 0:
            outlined = pygame.Surface((cw + 2, ch + 2), pygame.SRCALPHA)
            ol_col = (20, 16, 24, 155)
            mask_surf = mask.to_surface(setcolor=ol_col, unsetcolor=(0, 0, 0, 0))
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                outlined.blit(mask_surf, (1 + ox, 1 + oy))
            outlined.blit(canvas, (1, 1))
            canvas = outlined
    return canvas


def _paeth_predictor(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _load_png_stdlib(path: Path) -> pygame.Surface:
    """Minimal stdlib PNG decoder (8-bit non-interlaced RGBA/RGB/GA/G/Palette)."""
    data = path.read_bytes()
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG file")

    pos = 8
    width = height = bit_depth = color_type = interlace = 0
    saw_ihdr = False
    plte = b""
    trns = b""
    idat_parts: List[bytes] = []

    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk_start = pos + 8
        chunk_end = chunk_start + length
        if chunk_end + 4 > len(data):
            raise ValueError("Truncated PNG chunk")
        chunk = data[chunk_start:chunk_end]
        pos = chunk_end + 4
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("Invalid IHDR chunk")
            width, height, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", chunk)
            if comp != 0 or filt != 0 or interlace != 0 or bit_depth != 8:
                raise ValueError("Unsupported PNG encoding")
            saw_ihdr = True
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat_parts.append(chunk)
        elif ctype == b"IEND":
            break

    if not saw_ihdr or width <= 0 or height <= 0 or not idat_parts:
        raise ValueError("Incomplete PNG data")

    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if color_type not in bpp_map:
        raise ValueError(f"Unsupported PNG color type: {color_type}")
    bpp = bpp_map[color_type]
    stride = width * bpp
    raw = zlib.decompress(b"".join(idat_parts))
    if len(raw) < height * (1 + stride):
        raise ValueError("Truncated PNG pixel buffer")

    recon = bytearray(height * stride)
    src_off = 0
    for y in range(height):
        ftype = raw[src_off]
        src_off += 1
        row_off = y * stride
        prev_off = (y - 1) * stride
        for x in range(stride):
            val = raw[src_off + x]
            a = recon[row_off + x - bpp] if x >= bpp else 0
            b = recon[prev_off + x] if y > 0 else 0
            c = recon[prev_off + x - bpp] if (y > 0 and x >= bpp) else 0
            if ftype == 0:
                recon[row_off + x] = val
            elif ftype == 1:
                recon[row_off + x] = (val + a) & 0xFF
            elif ftype == 2:
                recon[row_off + x] = (val + b) & 0xFF
            elif ftype == 3:
                recon[row_off + x] = (val + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                recon[row_off + x] = (val + _paeth_predictor(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unknown PNG filter type: {ftype}")
        src_off += stride

    rgba = bytearray(width * height * 4)
    if color_type == 6:
        rgba[:] = recon
    elif color_type == 2:
        for i in range(width * height):
            si = i * 3
            di = i * 4
            rgba[di] = recon[si]
            rgba[di + 1] = recon[si + 1]
            rgba[di + 2] = recon[si + 2]
            rgba[di + 3] = 255
    elif color_type == 4:
        for i in range(width * height):
            g = recon[i * 2]
            di = i * 4
            rgba[di] = g
            rgba[di + 1] = g
            rgba[di + 2] = g
            rgba[di + 3] = recon[i * 2 + 1]
    elif color_type == 0:
        for i in range(width * height):
            g = recon[i]
            di = i * 4
            rgba[di] = g
            rgba[di + 1] = g
            rgba[di + 2] = g
            rgba[di + 3] = 255
    elif color_type == 3:
        for i in range(width * height):
            idx = recon[i]
            pi = idx * 3
            if pi + 2 >= len(plte):
                raise ValueError("PNG palette index out of range")
            di = i * 4
            rgba[di] = plte[pi]
            rgba[di + 1] = plte[pi + 1]
            rgba[di + 2] = plte[pi + 2]
            rgba[di + 3] = trns[idx] if idx < len(trns) else 255

    return pygame.image.frombytes(bytes(rgba), (width, height), "RGBA")


def _load_skin_image(path: Path) -> pygame.Surface:
    try:
        return pygame.image.load(str(path))
    except pygame.error:
        return _load_png_stdlib(path)


class MinecraftSkinManager:
    """Manages built-in and custom PNG skins from ``assets/skins/`` with caching."""

    def __init__(self, skins_dir: Path = settings.SKINS_DIR) -> None:
        self.skins_dir = Path(skins_dir)
        self._raw_cache: Dict[str, pygame.Surface] = {}
        self._parts_cache: Dict[Tuple[str, str], MinecraftSkinParts] = {}
        self._frame_cache: Dict[Tuple[str, str, str, int, int, bool, bool], pygame.Surface] = {}
        self._custom_files: Dict[str, Path] = {}
        self.reload_catalog()

    def reload_catalog(self) -> None:
        """Scan ``assets/skins/`` for user-provided ``*.png`` Minecraft skins."""
        self._custom_files.clear()
        if self.skins_dir.is_dir():
            for p in sorted(self.skins_dir.glob("*.png")):
                if p.is_file():
                    self._custom_files[p.stem] = p

    def list_skin_ids(self) -> List[str]:
        """Return ordered list of built-in IDs followed by discovered custom PNGs."""
        ids = list(BUILTIN_SKIN_IDS)
        for cid in sorted(self._custom_files):
            if cid not in ids:
                ids.append(cid)
        return ids

    def get_skin_label(self, skin_id: str) -> str:
        if skin_id in BUILTIN_SKIN_LABELS:
            return BUILTIN_SKIN_LABELS[skin_id]
        if skin_id in self._custom_files:
            return f"{skin_id} (PNG)"
        return BUILTIN_SKIN_LABELS["dora_mc"]

    def get_raw_skin(self, skin_id: str) -> pygame.Surface:
        if skin_id in self._raw_cache:
            return self._raw_cache[skin_id]
        if skin_id in self._custom_files:
            path = self._custom_files[skin_id]
            try:
                loaded = _load_skin_image(path)
                try:
                    loaded = loaded.convert_alpha()
                except pygame.error:
                    pass
                if is_valid_skin_surface(loaded):
                    self._raw_cache[skin_id] = loaded
                    return loaded
            except Exception:
                pass
        # Safe fallback to built-in skin (never crashes on corrupt/invalid PNG)
        surf = build_builtin_skin(skin_id if skin_id in BUILTIN_SKIN_IDS else "dora_mc")
        self._raw_cache[skin_id] = surf
        return surf

    def get_parts(self, skin_id: str, arm_model: str = "auto") -> MinecraftSkinParts:
        key = (skin_id, arm_model)
        if key not in self._parts_cache:
            raw = self.get_raw_skin(skin_id)
            self._parts_cache[key] = extract_skin_parts(raw, skin_id=skin_id, arm_model=arm_model)
        return self._parts_cache[key]

    def get_frame(
        self,
        skin_id: str,
        arm_model: str,
        state: str,
        frame_idx: int,
        scale: float,
        show_overlay: bool = True,
        hit_flash: bool = False,
    ) -> pygame.Surface:
        # Quantize scale to nearest 0.1 so caching stays tight and fast
        q_scale = max(5, int(round(scale * 10)))
        key = (skin_id, arm_model, state, frame_idx, q_scale, bool(show_overlay), bool(hit_flash))
        if key not in self._frame_cache:
            if len(self._frame_cache) > 512:
                self._frame_cache.clear()
            parts = self.get_parts(skin_id, arm_model=arm_model)
            self._frame_cache[key] = render_minecraft_player_surface(
                parts, state, frame_idx, scale=q_scale / 10.0,
                show_overlay=show_overlay, hit_flash=hit_flash,
            )
        return self._frame_cache[key]

    def draw_player(
        self,
        surf: pygame.Surface,
        x: float,
        bottom_y: float,
        skin_id: str,
        arm_model: str,
        state: str,
        frame_idx: int,
        scale: float,
        show_overlay: bool = True,
        hit_flash: bool = False,
    ) -> None:
        """Blit the articulated Minecraft skin player anchored precisely at feet `(x, bottom_y)`."""
        spr = self.get_frame(skin_id, arm_model, state, frame_idx, scale, show_overlay, hit_flash)
        if not hasattr(self, "_foot_pad_cache"):
            self._foot_pad_cache: Dict[int, int] = {}
        sid = id(spr)
        foot_pad = self._foot_pad_cache.get(sid)
        if foot_pad is None:
            mask = pygame.mask.from_surface(spr)
            rects = mask.get_bounding_rects()
            if rects:
                max_bottom = max(r.bottom for r in rects)
                foot_pad = max(0, spr.get_height() - max_bottom)
            else:
                foot_pad = 0
            if len(self._foot_pad_cache) > 512:
                self._foot_pad_cache.clear()
            self._foot_pad_cache[sid] = foot_pad
        dest_x = int(x - spr.get_width() * 0.48)
        dest_y = int(bottom_y - spr.get_height() + foot_pad)
        surf.blit(spr, (dest_x, dest_y))

    def clear_cache(self) -> None:
        self._raw_cache.clear()
        self._parts_cache.clear()
        self._frame_cache.clear()
        if hasattr(self, "_foot_pad_cache"):
            self._foot_pad_cache.clear()
        self.reload_catalog()
