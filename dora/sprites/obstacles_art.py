"""Detailed cel-outlined vector and 16-bit cel-pixel artwork for all obstacle types."""
from __future__ import annotations

import math
from typing import List, Tuple

import pygame

Color = Tuple[int, int, int]
OUTLINE: Color = (24, 16, 18)


def _r(v: float) -> int:
    return int(round(v))


def _ow(s: float) -> int:
    return max(1, int(round(0.85 * s)))


def _poly(surf: pygame.Surface, col: Color, pts: List[Tuple[float, float]], ow: int, outline: Color = OUTLINE) -> None:
    ipts = [(_r(x), _r(y)) for x, y in pts]
    pygame.draw.polygon(surf, col, ipts)
    pygame.draw.polygon(surf, outline, ipts, ow)


def _rect(
    surf: pygame.Surface,
    col: Color,
    rect: pygame.Rect,
    ow: int,
    radius: int = 0,
    outline: Color = OUTLINE,
) -> None:
    pygame.draw.rect(surf, col, rect, border_radius=radius)
    pygame.draw.rect(surf, outline, rect, ow, border_radius=radius)


def _draw_cactus(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    cx = x + w * 0.5
    body_w = max(4, w * 0.36)
    green = (56, 148, 68)
    green_hi = (98, 194, 96)
    green_dk = (32, 98, 46)
    sand = (214, 184, 114)

    # Small sandy soil mound
    pygame.draw.ellipse(surf, sand, pygame.Rect(_r(x + w * 0.14), _r(y + h - max(2, 3 * s)), max(4, _r(w * 0.72)), max(2, _r(4 * s))))

    # Left arm
    arm_lw = max(3, _r(body_w * 0.68))
    la_x = _r(cx - w * 0.42)
    la_y = _r(y + h * 0.28)
    _rect(surf, green, pygame.Rect(la_x, la_y, arm_lw, max(3, _r(h * 0.36))), ow, max(1, _r(1.8 * s)))
    _rect(surf, green, pygame.Rect(la_x, _r(la_y + h * 0.24), max(3, _r(cx - la_x)), arm_lw), ow, max(1, _r(1.4 * s)))

    # Right arm (slightly higher for natural saguaro silhouette)
    ra_x = _r(cx + w * 0.42 - arm_lw)
    ra_y = _r(y + h * 0.18)
    _rect(surf, green, pygame.Rect(ra_x, ra_y, arm_lw, max(3, _r(h * 0.38))), ow, max(1, _r(1.8 * s)))
    _rect(surf, green, pygame.Rect(_r(cx), _r(ra_y + h * 0.26), max(3, _r(ra_x + arm_lw - cx)), arm_lw), ow, max(1, _r(1.4 * s)))

    # Main central trunk
    trunk = pygame.Rect(_r(cx - body_w * 0.5), y + max(1, _r(1.2 * s)), _r(body_w), max(4, _r(h - 1.5 * s)))
    _rect(surf, green, trunk, ow, max(2, _r(body_w * 0.48)))

    # Vertical ribs (highlight & shadow)
    pygame.draw.line(surf, green_hi, (_r(trunk.left + trunk.width * 0.32), trunk.top + 2), (_r(trunk.left + trunk.width * 0.32), trunk.bottom - 2), max(1, _r(0.7 * s)))
    pygame.draw.line(surf, green_dk, (_r(trunk.right - trunk.width * 0.28), trunk.top + 2), (_r(trunk.right - trunk.width * 0.28), trunk.bottom - 2), max(1, _r(0.8 * s)))

    # Cream spines
    spine = (248, 240, 206)
    for frac in (0.28, 0.50, 0.72):
        sy = _r(y + h * frac)
        pygame.draw.line(surf, spine, (trunk.left - max(1, _r(1.0 * s)), sy), (trunk.left + 1, sy), 1)
        pygame.draw.line(surf, spine, (trunk.right - 1, sy), (trunk.right + max(1, _r(1.0 * s)), sy), 1)

    # Small blooming pink-yellow flower bud on top & arm sheen highlights
    pygame.draw.line(surf, green_hi, (la_x + 1, la_y + 2), (la_x + 1, _r(la_y + h * 0.24)), max(1, _r(0.7 * s)))
    pygame.draw.line(surf, green_hi, (ra_x + 1, ra_y + 2), (ra_x + 1, _r(ra_y + h * 0.26)), max(1, _r(0.7 * s)))
    fx, fy = _r(cx), trunk.top + max(1, _r(1.0 * s))
    for ang_i in range(5):
        ang = ang_i * (math.tau / 5.0)
        px = _r(fx + math.cos(ang) * 1.4 * s)
        py = _r(fy + math.sin(ang) * 1.1 * s)
        pygame.draw.circle(surf, (248, 108, 146), (px, py), max(1, _r(1.0 * s)))
    pygame.draw.circle(surf, (252, 226, 92), (fx, fy), max(1, _r(0.9 * s)))


def _draw_fallen_tree(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, midnight: bool = False) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    bark = (82, 62, 92) if midnight else (122, 74, 38)
    bark_dk = (50, 38, 62) if midnight else (80, 46, 22)
    bark_hi = (114, 90, 126) if midnight else (158, 102, 58)
    wood = (176, 152, 168) if midnight else (216, 168, 104)
    ring = (114, 92, 118) if midnight else (152, 104, 52)
    moss = (118, 232, 146) if midnight else (74, 156, 62)
    moss_hi = (172, 250, 184) if midnight else (116, 198, 86)

    # Ground shadow
    pygame.draw.ellipse(surf, (26, 22, 20), pygame.Rect(x, y + h - max(2, _r(2.4 * s)), w, max(2, _r(3.4 * s))))

    # Exposed jagged roots on the left end
    root_pts = [
        (x + w * 0.22, y + h * 0.34),
        (x - w * 0.04, y + h * 0.14),
        (x + w * 0.08, y + h * 0.44),
        (x - w * 0.06, y + h * 0.72),
        (x + w * 0.16, y + h * 0.78),
        (x + w * 0.06, y + h * 0.96),
        (x + w * 0.28, y + h * 0.88),
    ]
    _poly(surf, bark_dk, root_pts, ow)

    # Fallen trunk body
    trunk_y = _r(y + h * 0.28)
    trunk_h = max(4, _r(h * 0.68))
    trunk = pygame.Rect(_r(x + w * 0.14), trunk_y, max(6, _r(w * 0.76)), trunk_h)
    _rect(surf, bark, trunk, ow, max(2, _r(2.2 * s)))

    # Bark grain stripes
    pygame.draw.line(surf, bark_hi, (trunk.left + 3, trunk.top + max(1, _r(1.5 * s))), (trunk.right - 3, trunk.top + max(1, _r(1.5 * s))), max(1, _r(0.8 * s)))
    pygame.draw.line(surf, bark_dk, (trunk.left + 2, trunk.bottom - max(1, _r(1.8 * s))), (trunk.right - 3, trunk.bottom - max(1, _r(1.8 * s))), max(1, _r(1.0 * s)))
    for i in (0.28, 0.54, 0.78):
        gx = _r(trunk.left + trunk.width * i)
        pygame.draw.line(surf, bark_dk, (gx, trunk.top + 2), (gx + max(1, _r(1.5 * s)), trunk.bottom - 2), 1)

    # Heartwood cut face on right end with tree rings
    end_w = max(4, _r(w * 0.18))
    end_r = pygame.Rect(_r(trunk.right - end_w * 0.6), trunk.top, end_w, trunk_h)
    pygame.draw.ellipse(surf, wood, end_r)
    pygame.draw.ellipse(surf, OUTLINE, end_r, ow)
    inner = end_r.inflate(-max(2, _r(2.0 * s)), -max(2, _r(2.0 * s)))
    if inner.width > 1 and inner.height > 1:
        pygame.draw.ellipse(surf, ring, inner, 1)

    # Broken stub twig + leafy moss cluster on top of trunk
    twig_pts = [
        (x + w * 0.52, trunk.top + 1),
        (x + w * 0.58, y + h * 0.04),
        (x + w * 0.66, y + h * 0.08),
        (x + w * 0.60, trunk.top + 1),
    ]
    _poly(surf, bark_dk, twig_pts, ow)
    pygame.draw.ellipse(surf, moss, pygame.Rect(_r(x + w * 0.30), trunk.top - max(1, _r(1.4 * s)), max(4, _r(w * 0.24)), max(3, _r(3.4 * s))))
    pygame.draw.ellipse(surf, moss_hi, pygame.Rect(_r(x + w * 0.33), trunk.top - max(1, _r(1.2 * s)), max(2, _r(w * 0.12)), max(2, _r(1.8 * s))))
    pygame.draw.circle(surf, moss, (_r(x + w * 0.64), _r(y + h * 0.10)), max(2, _r(2.4 * s)))
    pygame.draw.circle(surf, moss_hi, (_r(x + w * 0.62), _r(y + h * 0.06)), max(1, _r(1.1 * s)))


def _draw_log(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    bark = (132, 80, 38)
    bark_dk = (84, 48, 22)
    wood = (214, 166, 102)
    moss = (78, 164, 62)

    _rect(surf, bark, pygame.Rect(x, y + max(1, _r(1 * s)), max(6, w - max(2, _r(2 * s))), h - max(1, _r(1 * s))), ow, max(2, _r(3 * s)))
    pygame.draw.line(surf, bark_dk, (x + 3, _r(y + h * 0.45)), (x + w - 5, _r(y + h * 0.45)), max(1, _r(0.8 * s)))
    pygame.draw.line(surf, bark_dk, (x + 2, _r(y + h * 0.72)), (x + w - 4, _r(y + h * 0.72)), max(1, _r(0.9 * s)))
    # Growth ring end cap + cylindrical highlight & bark knot
    pygame.draw.line(surf, (176, 118, 66), (x + 3, _r(y + h * 0.26)), (x + w - 6, _r(y + h * 0.26)), max(1, _r(1.0 * s)))
    pygame.draw.ellipse(surf, (78, 44, 20), pygame.Rect(_r(x + w * 0.42), _r(y + h * 0.52), max(2, _r(3.2 * s)), max(2, _r(2.0 * s))))
    end_w = max(4, _r(w * 0.28))
    end_r = pygame.Rect(x + w - end_w, y + max(1, _r(1 * s)), end_w, h - max(1, _r(1 * s)))
    pygame.draw.ellipse(surf, wood, end_r)
    pygame.draw.ellipse(surf, OUTLINE, end_r, ow)
    inner = end_r.inflate(-max(2, _r(2.0 * s)), -max(2, _r(2.0 * s)))
    if inner.width > 1 and inner.height > 1:
        pygame.draw.ellipse(surf, (150, 102, 52), inner, 1)
    # Moss cap
    pygame.draw.ellipse(surf, moss, pygame.Rect(_r(x + w * 0.18), y, max(3, _r(w * 0.34)), max(2, _r(3.2 * s))))


def _draw_rock(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pts = [
        (x + w * 0.04, y + h * 0.96),
        (x + w * 0.12, y + h * 0.42),
        (x + w * 0.36, y + h * 0.08),
        (x + w * 0.72, y + h * 0.14),
        (x + w * 0.96, y + h * 0.56),
        (x + w * 0.92, y + h * 0.96),
    ]
    _poly(surf, (124, 130, 138), pts, ow)
    # Lit facet & dark lower facet
    pygame.draw.polygon(surf, (176, 184, 194), [(_r(x + w * 0.18), _r(y + h * 0.44)), (_r(x + w * 0.38), _r(y + h * 0.12)), (_r(x + w * 0.62), _r(y + h * 0.22)), (_r(x + w * 0.48), _r(y + h * 0.56))])
    pygame.draw.polygon(surf, (82, 86, 94), [(_r(x + w * 0.48), _r(y + h * 0.56)), (_r(x + w * 0.92), _r(y + h * 0.58)), (_r(x + w * 0.88), _r(y + h * 0.94)), (_r(x + w * 0.12), _r(y + h * 0.94))])
    pygame.draw.line(surf, (62, 66, 72), (_r(x + w * 0.56), _r(y + h * 0.32)), (_r(x + w * 0.66), _r(y + h * 0.62)), 1)
    # Moss touch & companion pebble
    pygame.draw.ellipse(surf, (76, 152, 64), pygame.Rect(_r(x + w * 0.28), _r(y + h * 0.08), max(3, _r(w * 0.30)), max(2, _r(2.8 * s))))
    pygame.draw.line(surf, (216, 224, 232), (_r(x + w * 0.26), _r(y + h * 0.28)), (_r(x + w * 0.44), _r(y + h * 0.14)), max(1, _r(0.8 * s)))
    peb = pygame.Rect(_r(x - w * 0.04), _r(y + h * 0.78), max(3, _r(w * 0.22)), max(2, _r(h * 0.22)))
    pygame.draw.ellipse(surf, (108, 114, 124), peb)
    pygame.draw.ellipse(surf, OUTLINE, peb, 1)


def _draw_branch(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    # Horizontal bough across top
    _rect(surf, (112, 70, 34), pygame.Rect(x, y + max(1, _r(1.5 * s)), w, max(3, _r(h * 0.30))), ow, max(1, _r(1.5 * s)))
    # Hanging vines
    for fx in (0.22, 0.78):
        vx = _r(x + w * fx)
        pygame.draw.line(surf, (44, 118, 42), (vx, _r(y + h * 0.32)), (vx, _r(y + h * 0.94)), max(1, _r(0.8 * s)))
    # Layered leaf clusters
    for fx, fy, rad, col in (
        (0.18, 0.45, 4.2, (48, 134, 48)),
        (0.42, 0.52, 4.6, (68, 166, 62)),
        (0.68, 0.46, 4.4, (48, 134, 48)),
        (0.84, 0.56, 3.6, (88, 188, 72)),
        (0.52, 0.62, 3.4, (88, 188, 72)),
    ):
        cx, cy = _r(x + w * fx), _r(y + h * fy)
        rr = max(2, _r(rad * s * 0.9))
        pygame.draw.circle(surf, col, (cx, cy), rr)
        pygame.draw.circle(surf, OUTLINE, (cx, cy), rr, ow)


def _draw_fence(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    wood = (176, 122, 64)
    wood_dk = (126, 80, 38)
    # Two horizontal rails
    for fy in (0.34, 0.68):
        _rect(surf, wood_dk, pygame.Rect(x, _r(y + h * fy), w, max(2, _r(h * 0.16))), ow, 1)
    # Pointed vertical pickets
    for i in range(3):
        px = _r(x + w * (0.10 + i * 0.34))
        pw = max(3, _r(w * 0.18))
        pts = [(px, y + h), (px, _r(y + h * 0.22)), (px + pw * 0.5, y), (px + pw, _r(y + h * 0.22)), (px + pw, y + h)]
        _poly(surf, wood, pts, ow)
        pygame.draw.circle(surf, (62, 60, 66), (_r(px + pw * 0.5), _r(y + h * 0.42)), max(1, _r(0.55 * s)))
        pygame.draw.circle(surf, (62, 60, 66), (_r(px + pw * 0.5), _r(y + h * 0.76)), max(1, _r(0.55 * s)))


def _draw_haystack(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pts = [
        (x, y + h),
        (x + w * 0.08, y + h * 0.42),
        (x + w * 0.32, y + h * 0.08),
        (x + w * 0.68, y + h * 0.08),
        (x + w * 0.92, y + h * 0.42),
        (x + w, y + h),
    ]
    _poly(surf, (238, 194, 60), pts, ow)
    pygame.draw.polygon(surf, (192, 142, 34), [(_r(x + w * 0.04), _r(y + h * 0.66)), (_r(x + w * 0.96), _r(y + h * 0.66)), (x + w, y + h), (x, y + h)])
    # Straw hatching
    for i in range(5):
        sx = _r(x + w * (0.18 + i * 0.16))
        pygame.draw.line(surf, (254, 232, 118), (sx, _r(y + h * 0.22)), (sx - max(1, _r(1.5 * s)), _r(y + h * 0.58)), 1)
        pygame.draw.line(surf, (158, 112, 24), (sx, _r(y + h * 0.62)), (sx + max(1, _r(1.5 * s)), _r(y + h * 0.92)), 1)
    # Rope band
    pygame.draw.line(surf, (132, 82, 36), (_r(x + w * 0.08), _r(y + h * 0.52)), (_r(x + w * 0.92), _r(y + h * 0.52)), max(1, _r(1.0 * s)))


def _draw_cart(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    wood = (162, 98, 52)
    wood_dk = (112, 62, 30)
    # Hay mound on top
    pygame.draw.ellipse(surf, (238, 194, 62), pygame.Rect(_r(x + w * 0.12), y, max(4, _r(w * 0.76)), max(3, _r(h * 0.42))))
    pygame.draw.ellipse(surf, OUTLINE, pygame.Rect(_r(x + w * 0.12), y, max(4, _r(w * 0.76)), max(3, _r(h * 0.42))), ow)
    # Wagon box
    box = pygame.Rect(x, _r(y + h * 0.26), w, max(4, _r(h * 0.50)))
    _rect(surf, wood, box, ow, max(1, _r(1.2 * s)))
    for fx in (0.33, 0.66):
        lx = _r(x + w * fx)
        pygame.draw.line(surf, wood_dk, (lx, box.top + 1), (lx, box.bottom - 1), 1)
    # Two spoked wheels
    wr = max(2, _r(h * 0.22))
    for fx in (0.24, 0.76):
        wc = (_r(x + w * fx), y + h - wr)
        pygame.draw.circle(surf, (88, 56, 34), wc, wr)
        pygame.draw.circle(surf, OUTLINE, wc, wr, ow)
        pygame.draw.circle(surf, (198, 152, 86), wc, max(1, _r(wr * 0.35)))


def _draw_root(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pts = [
        (x, y + h),
        (x + w * 0.14, y + h * 0.42),
        (x + w * 0.40, y + h * 0.12),
        (x + w * 0.62, y + h * 0.22),
        (x + w * 0.88, y + h * 0.48),
        (x + w, y + h),
        (x + w * 0.70, y + h),
        (x + w * 0.54, y + h * 0.56),
        (x + w * 0.36, y + h * 0.54),
        (x + w * 0.24, y + h),
    ]
    _poly(surf, (132, 74, 84), pts, ow)
    pygame.draw.line(surf, (176, 108, 118), (_r(x + w * 0.24), _r(y + h * 0.46)), (_r(x + w * 0.52), _r(y + h * 0.22)), max(1, _r(0.8 * s)))
    # Fallen cherry blossom petals resting on the root
    for fx, fy in ((0.36, 0.18), (0.64, 0.34), (0.78, 0.56)):
        pygame.draw.circle(surf, (255, 186, 212), (_r(x + w * fx), _r(y + h * fy)), max(1, _r(1.1 * s)))


def _draw_floating_platform(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    bob = int(round(math.sin(t * 3.0 + x * 0.05) * 1.2 * s))
    ry = y + bob
    # Enchanted glow beneath
    pygame.draw.ellipse(surf, (255, 198, 224), pygame.Rect(_r(x + w * 0.18), _r(ry + h * 0.68), max(4, _r(w * 0.64)), max(2, _r(3.2 * s))))
    # Stone / blossom deck
    deck = pygame.Rect(x, ry + max(1, _r(h * 0.18)), w, max(4, _r(h * 0.52)))
    _rect(surf, (238, 148, 184), deck, ow, max(1, _r(2.0 * s)))
    pygame.draw.rect(surf, (255, 206, 224), pygame.Rect(deck.left + 2, deck.top + 1, max(2, deck.width - 4), max(1, _r(2.0 * s))), border_radius=1)
    # Hanging stone teeth / petals
    for fx in (0.20, 0.50, 0.80):
        px = _r(x + w * fx)
        _poly(surf, (152, 92, 122), [(px - 2 * s, deck.bottom - 1), (px + 2 * s, deck.bottom - 1), (px, ry + h)], ow)


def _draw_water_pit(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    # Dark muddy rim
    pygame.draw.ellipse(surf, (38, 48, 34), pygame.Rect(x - 1, y - 1, w + 2, h + 2))
    # Murky water body
    pygame.draw.ellipse(surf, (36, 108, 148), rect)
    pygame.draw.ellipse(surf, (20, 68, 98), pygame.Rect(x + 2, _r(y + h * 0.35), max(2, w - 4), max(2, _r(h * 0.55))))
    # Shimmering ripple arcs
    shift = math.sin(t * 4.0) * 1.5 * s
    pygame.draw.line(surf, (148, 218, 232), (_r(x + w * 0.22 + shift), _r(y + h * 0.36)), (_r(x + w * 0.44 + shift), _r(y + h * 0.36)), max(1, _r(0.8 * s)))
    pygame.draw.line(surf, (148, 218, 232), (_r(x + w * 0.56 - shift), _r(y + h * 0.62)), (_r(x + w * 0.78 - shift), _r(y + h * 0.62)), max(1, _r(0.8 * s)))
    # Tiny green lily pad
    pygame.draw.circle(surf, (78, 166, 72), (_r(x + w * 0.72), _r(y + h * 0.42)), max(1, _r(2.2 * s)))


def _draw_poison_plant(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    cx = x + w * 0.5
    # Serrated base leaves
    _poly(surf, (62, 162, 52), [(cx, y + h), (x, y + h * 0.56), (x + w * 0.26, y + h * 0.66), (x + w * 0.34, y + h)], ow)
    _poly(surf, (62, 162, 52), [(cx, y + h), (x + w, y + h * 0.56), (x + w * 0.74, y + h * 0.66), (x + w * 0.66, y + h)], ow)
    # Thick green stem
    _rect(surf, (88, 196, 66), pygame.Rect(_r(cx - w * 0.12), _r(y + h * 0.34), max(3, _r(w * 0.24)), max(3, _r(h * 0.64))), ow, 1)
    # Spotted purple toxic bulb head
    bulb = pygame.Rect(_r(x + w * 0.12), y, max(6, _r(w * 0.76)), max(5, _r(h * 0.48)))
    pygame.draw.ellipse(surf, (198, 66, 182), bulb)
    pygame.draw.ellipse(surf, OUTLINE, bulb, ow)
    pygame.draw.circle(surf, (252, 184, 240), (_r(bulb.left + bulb.width * 0.30), _r(bulb.top + bulb.height * 0.36)), max(1, _r(1.3 * s)))
    pygame.draw.circle(surf, (148, 250, 92), (_r(bulb.left + bulb.width * 0.68), _r(bulb.top + bulb.height * 0.52)), max(1, _r(1.2 * s)))
    # Floating toxic spore
    sy = _r(y - (2.0 + math.sin(t * 5.0 + x * 0.1) * 1.8) * s)
    pygame.draw.circle(surf, (164, 252, 102), (_r(cx + math.cos(t * 3.0) * 3.0 * s), sy), max(1, _r(1.0 * s)))


def _draw_broken_bridge(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    wood = (142, 98, 62)
    # Dark pit center
    pygame.draw.rect(surf, (22, 18, 22), pygame.Rect(_r(x + w * 0.36), _r(y + h * 0.25), max(3, _r(w * 0.28)), max(3, _r(h * 0.75))))
    # Jagged left & right broken plank halves
    _poly(surf, wood, [(x, y + h), (x, y + h * 0.22), (x + w * 0.42, y + h * 0.14), (x + w * 0.34, y + h * 0.56), (x + w * 0.38, y + h)], ow)
    _poly(surf, wood, [(x + w, y + h), (x + w, y + h * 0.22), (x + w * 0.58, y + h * 0.14), (x + w * 0.66, y + h * 0.56), (x + w * 0.62, y + h)], ow)
    # Frayed rope line across gap
    pygame.draw.line(surf, (192, 162, 108), (_r(x + w * 0.08), _r(y + h * 0.18)), (_r(x + w * 0.36), _r(y + h * 0.44)), 1)
    pygame.draw.line(surf, (192, 162, 108), (_r(x + w * 0.92), _r(y + h * 0.18)), (_r(x + w * 0.64), _r(y + h * 0.44)), 1)


def _draw_barrel(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    body = pygame.Rect(x, y, w, h)
    pygame.draw.ellipse(surf, (152, 88, 44), body)
    pygame.draw.ellipse(surf, OUTLINE, body, ow)
    # Stave lines
    for fx in (0.32, 0.50, 0.68):
        lx = _r(x + w * fx)
        pygame.draw.line(surf, (98, 54, 24), (lx, y + 2), (lx, y + h - 2), 1)
    # Two riveted iron hoops
    for fy in (0.26, 0.68):
        hy = _r(y + h * fy)
        pygame.draw.rect(surf, (116, 122, 134), pygame.Rect(x + 1, hy, max(2, w - 2), max(2, _r(2.0 * s))))
        pygame.draw.rect(surf, OUTLINE, pygame.Rect(x + 1, hy, max(2, w - 2), max(2, _r(2.0 * s))), 1)


def _draw_crate(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (186, 132, 72), rect, ow, 1)
    inner = rect.inflate(-max(2, _r(3.0 * s)), -max(2, _r(3.0 * s)))
    if inner.width > 2 and inner.height > 2:
        _rect(surf, (148, 98, 50), inner, 1)
        pygame.draw.line(surf, (186, 132, 72), inner.topleft, inner.bottomright, max(1, _r(1.4 * s)))
        pygame.draw.line(surf, (186, 132, 72), inner.bottomleft, inner.topright, max(1, _r(1.0 * s)))
    # Corner nails
    for cx, cy in ((x + 2, y + 2), (x + w - 2, y + 2), (x + 2, y + h - 2), (x + w - 2, y + h - 2)):
        pygame.draw.circle(surf, (58, 52, 48), (cx, cy), max(1, _r(0.5 * s)))


def _draw_shadow(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    bob = int(round(math.sin(t * 4.5 + x * 0.08) * 1.4 * s))
    ry = y + bob
    pts = [
        (x + w * 0.04, ry + h * 0.88),
        (x + w * 0.14, ry + h * 0.24),
        (x + w * 0.50, ry),
        (x + w * 0.86, ry + h * 0.24),
        (x + w * 0.96, ry + h * 0.88),
        (x + w * 0.72, ry + h * 0.68),
        (x + w * 0.50, ry + h * 0.96),
        (x + w * 0.28, ry + h * 0.68),
    ]
    _poly(surf, (34, 24, 68), pts, ow, (14, 10, 32))
    # Glowing eerie eyes
    ey = _r(ry + h * 0.42)
    pygame.draw.ellipse(surf, (238, 86, 210), pygame.Rect(_r(x + w * 0.26), ey, max(2, _r(3.2 * s)), max(1, _r(2.0 * s))))
    pygame.draw.ellipse(surf, (238, 86, 210), pygame.Rect(_r(x + w * 0.58), ey, max(2, _r(3.2 * s)), max(1, _r(2.0 * s))))


def _draw_bamboo_cluster(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    stalks = ((0.18, 0.14, 0.22), (0.48, 0.02, 0.24), (0.76, 0.22, 0.20))
    for fx, top_f, wf in stalks:
        sx_r = _r(x + w * fx)
        sw = max(3, _r(w * wf))
        st_y = _r(y + h * top_f)
        sh = max(5, y + h - st_y)
        _rect(surf, (92, 180, 62), pygame.Rect(sx_r - sw // 2, st_y, sw, sh), ow, 1)
        pygame.draw.line(surf, (156, 224, 96), (sx_r - max(1, sw // 4), st_y + 2), (sx_r - max(1, sw // 4), y + h - 2), 1)
        # Bamboo segment joints
        for jf in (0.30, 0.56, 0.80):
            jy = _r(st_y + sh * jf)
            pygame.draw.line(surf, (46, 108, 36), (sx_r - sw // 2, jy), (sx_r + sw // 2, jy), max(1, _r(0.8 * s)))
        # Tiny leafy tuft at top
        pygame.draw.ellipse(surf, (62, 152, 52), pygame.Rect(sx_r - max(2, _r(3 * s)), st_y - max(1, _r(2 * s)), max(4, _r(6 * s)), max(2, _r(3 * s))))


def _draw_sandstone_block(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (226, 192, 118), rect, ow, max(1, _r(1.2 * s)))
    pygame.draw.rect(surf, (244, 218, 154), pygame.Rect(x + 2, y + 2, max(2, w - 4), max(2, _r(h * 0.25))))
    pygame.draw.rect(surf, (182, 140, 74), pygame.Rect(x + 2, _r(y + h * 0.72), max(2, w - 4), max(2, _r(h * 0.24))))
    # Carved temple zig-zag motif
    cy = _r(y + h * 0.50)
    pygame.draw.line(surf, (162, 116, 56), (x + 2, cy), (x + w - 2, cy), 1)
    pygame.draw.rect(surf, (162, 116, 56), pygame.Rect(_r(x + w * 0.36), _r(y + h * 0.36), max(3, _r(w * 0.28)), max(3, _r(h * 0.28))), 1)


def _draw_snow_drift(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pts = [
        (x, y + h),
        (x + w * 0.14, y + h * 0.42),
        (x + w * 0.44, y + h * 0.08),
        (x + w * 0.76, y + h * 0.28),
        (x + w, y + h),
    ]
    _poly(surf, (232, 244, 254), pts, ow, (92, 128, 162))
    pygame.draw.polygon(
        surf, (176, 208, 234),
        [(_r(x + w * 0.18), _r(y + h * 0.72)), (_r(x + w * 0.88), _r(y + h * 0.62)), (x + w - 1, y + h - 1), (x + 1, y + h - 1)],
    )
    pygame.draw.line(surf, (255, 255, 255), (_r(x + w * 0.26), _r(y + h * 0.38)), (_r(x + w * 0.56), _r(y + h * 0.20)), max(1, _r(1.1 * s)))


def _draw_ice_spike(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pts = [
        (x + w * 0.06, y + h),
        (x + w * 0.22, y + h * 0.42),
        (x + w * 0.48, y),
        (x + w * 0.76, y + h * 0.36),
        (x + w * 0.94, y + h),
    ]
    _poly(surf, (108, 202, 244), pts, ow, (28, 72, 118))
    # Bright crystalline facet & frosted snow base
    pygame.draw.polygon(
        surf, (206, 244, 255),
        [(_r(x + w * 0.48), y + 1), (_r(x + w * 0.26), _r(y + h * 0.44)), (_r(x + w * 0.44), _r(y + h * 0.96))],
    )
    # Dark blue shadow facet
    pygame.draw.polygon(
        surf, (62, 148, 208),
        [(_r(x + w * 0.48), y + 1), (_r(x + w * 0.74), _r(y + h * 0.38)), (_r(x + w * 0.90), y + h - 1), (_r(x + w * 0.52), y + h - 1)],
    )
    pygame.draw.line(surf, (255, 255, 255), (_r(x + w * 0.46), y + 2), (_r(x + w * 0.34), _r(y + h * 0.52)), max(1, _r(0.9 * s)))
    pygame.draw.ellipse(surf, (232, 246, 255), pygame.Rect(_r(x + w * 0.04), y + h - max(3, _r(3.2 * s)), max(4, _r(w * 0.92)), max(2, _r(3.4 * s))))


def _draw_terracotta_pillar(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (186, 88, 54), rect, ow, 1)
    bands = ((0.16, (218, 128, 68)), (0.38, (238, 198, 126)), (0.58, (148, 58, 38)), (0.78, (212, 112, 54)))
    bh = max(2, _r(h * 0.14))
    for fy, col in bands:
        pygame.draw.rect(surf, col, pygame.Rect(x + 1, _r(y + h * fy), max(2, w - 2), bh))
    pygame.draw.rect(surf, OUTLINE, rect, ow, 1)


def _draw_acacia_log(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (112, 102, 92), pygame.Rect(x, y + max(1, _r(1 * s)), max(6, w - 2), h - max(1, _r(1 * s))), ow, max(2, _r(2.6 * s)))
    pygame.draw.line(surf, (78, 70, 62), (x + 2, _r(y + h * 0.46)), (x + w - 5, _r(y + h * 0.46)), 1)
    # Warm orange savanna acacia heartwood end
    ew = max(4, _r(w * 0.28))
    er = pygame.Rect(x + w - ew, y + max(1, _r(1 * s)), ew, h - max(1, _r(1 * s)))
    pygame.draw.ellipse(surf, (212, 104, 48), er)
    pygame.draw.ellipse(surf, OUTLINE, er, ow)


def _draw_nether_brick(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (66, 26, 36), rect, ow, 1)
    # Brick mortar courses
    for r in range(1, 4):
        ry = _r(y + h * (r / 4.0))
        pygame.draw.line(surf, (38, 14, 22), (x + 1, ry), (x + w - 1, ry), 1)
        off = 0 if r % 2 == 0 else w // 4
        pygame.draw.line(surf, (38, 14, 22), (x + w // 2 + off // 2, ry), (x + w // 2 + off // 2, _r(y + h * min(1.0, (r + 1) / 4.0))), 1)
    # Ember rim glow on top & warm lava-bounce on bottom
    pygame.draw.line(surf, (248, 134, 48), (x + 2, y + 1), (x + w - 2, y + 1), max(1, _r(1.1 * s)))
    pygame.draw.line(surf, (148, 52, 42), (x + 2, y + h - 2), (x + w - 2, y + h - 2), max(1, _r(0.9 * s)))


def _draw_magma_block(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    glow_r = max(6, int(max(w, h) * 0.75))
    aura = pygame.Surface((glow_r * 2 + 2, glow_r * 2 + 2), pygame.SRCALPHA)
    alpha = int(38 + 20 * math.sin(t * 5.0))
    pygame.draw.circle(aura, (255, 118, 32, alpha), (glow_r + 1, glow_r + 1), glow_r)
    surf.blit(aura, (_r(x + w * 0.5) - glow_r - 1, _r(y + h * 0.5) - glow_r - 1))
    _rect(surf, (58, 28, 24), rect, ow, max(1, _r(1.5 * s)))
    glow_col = (255, 178 + int(45 * math.sin(t * 6.0)), 48)
    pygame.draw.line(surf, glow_col, (_r(x + w * 0.2), y + 2), (_r(x + w * 0.48), _r(y + h * 0.56)), max(1, _r(1.6 * s)))
    pygame.draw.line(surf, glow_col, (_r(x + w * 0.48), _r(y + h * 0.56)), (_r(x + w * 0.82), _r(y + h * 0.26)), max(1, _r(1.3 * s)))
    pygame.draw.line(surf, (244, 88, 24), (_r(x + w * 0.48), _r(y + h * 0.56)), (_r(x + w * 0.34), y + h - 2), max(1, _r(1.3 * s)))
    pygame.draw.circle(surf, (255, 244, 152), (_r(x + w * 0.48), _r(y + h * 0.56)), max(1, _r(1.2 * s)))


def _draw_lava_pool(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    aura = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
    pygame.draw.ellipse(aura, (255, 118, 28, 52), aura.get_rect())
    surf.blit(aura, (x - 5, y - 5))
    pygame.draw.ellipse(surf, (58, 18, 16), pygame.Rect(x - 1, y - 1, w + 2, h + 2))
    pygame.draw.ellipse(surf, (238, 86, 20), rect)
    pygame.draw.ellipse(surf, (255, 184, 42), rect.inflate(-max(4, _r(w * 0.24)), -max(2, _r(h * 0.36))))
    bx = _r(x + w * (0.35 + 0.1 * math.sin(t * 4.0)))
    by = _r(y + h * 0.42)
    pygame.draw.circle(surf, (255, 244, 152), (bx, by), max(1, _r(1.6 * s)))
    bx2 = _r(x + w * (0.68 - 0.08 * math.cos(t * 3.5)))
    by2 = _r(y + h * 0.58)
    pygame.draw.circle(surf, (255, 224, 110), (bx2, by2), max(1, _r(1.1 * s)))


def _draw_dripstone(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    for fx, len_f in ((0.22, 0.82), (0.52, 1.0), (0.80, 0.72)):
        cx = x + w * fx
        tw = max(3, w * 0.22)
        _poly(surf, (142, 112, 92), [(cx - tw, y), (cx + tw, y), (cx, y + h * len_f)], ow)
    # Dripping water bead
    dy = _r(y + h + ((t * 18.0) % 6.0) * s)
    pygame.draw.circle(surf, (124, 212, 248), (_r(x + w * 0.52), min(_r(y + h + 5 * s), dy)), max(1, _r(0.9 * s)))


def _draw_glow_vine(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pygame.draw.rect(surf, (52, 108, 52), pygame.Rect(x, y, w, max(3, _r(h * 0.24))))
    for fx in (0.20, 0.50, 0.80):
        vx = _r(x + w * fx)
        pygame.draw.line(surf, (68, 158, 68), (vx, y + 2), (vx, y + h - 2), max(1, _r(1.3 * s)))
        by = _r(y + h * (0.45 if fx != 0.50 else 0.72))
        pulse = max(2, _r((2.0 + 0.3 * math.sin(t * 5.0 + fx * 6.0)) * s))
        hr = pulse * 2 + 2
        halo = pygame.Surface((hr * 2, hr * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (255, 224, 92, 68), (hr, hr), hr)
        surf.blit(halo, (vx - hr, by - hr))
        pygame.draw.circle(surf, (252, 214, 78), (vx, by), pulse)
        pygame.draw.circle(surf, (255, 248, 198), (vx, by), max(1, pulse // 2))


def _draw_frozen_icicle(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    pygame.draw.rect(surf, (224, 244, 255), pygame.Rect(x, y, w, max(3, _r(h * 0.22))))
    for fx, len_f in ((0.18, 0.80), (0.48, 1.0), (0.78, 0.86)):
        cx = x + w * fx
        tw = max(3, w * 0.18)
        _poly(surf, (132, 218, 252), [(cx - tw, y + 2), (cx + tw, y + 2), (cx, y + h * len_f)], ow, (38, 92, 148))
        pygame.draw.line(surf, (242, 252, 255), (_r(cx - tw * 0.3), y + 3), (_r(cx), _r(y + h * len_f * 0.7)), 1)


def _draw_end_crystal(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int, t: float) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    cx = x + w * 0.5
    # Obsidian base pedestal with magenta edge trim
    base = pygame.Rect(x + 2, _r(y + h * 0.76), max(6, w - 4), max(3, _r(h * 0.24)))
    _rect(surf, (30, 22, 48), base, ow, 1)
    pygame.draw.line(surf, (132, 62, 168), (base.left + 2, base.top + 1), (base.right - 2, base.top + 1), 1)
    # Pulsing void aura & floating crystal diamond
    bob = math.sin(t * 4.0) * 1.6 * s
    cy = y + h * 0.40 + bob
    rad = max(4, min(w, h) * 0.36)
    aura_r = max(6, int(rad * 1.9))
    aura = pygame.Surface((aura_r * 2 + 2, aura_r * 2 + 2), pygame.SRCALPHA)
    pygame.draw.circle(aura, (224, 96, 255, 62 + int(28 * math.sin(t * 5.0))), (aura_r + 1, aura_r + 1), aura_r)
    surf.blit(aura, (_r(cx) - aura_r - 1, _r(cy) - aura_r - 1))
    # Orbiting mini ender shards
    for ang_off in (0.0, math.pi):
        ang = t * 3.2 + ang_off
        ox = _r(cx + math.cos(ang) * rad * 1.15)
        oy = _r(cy + math.sin(ang) * rad * 0.45)
        pygame.draw.circle(surf, (250, 198, 255), (ox, oy), max(1, _r(1.1 * s)))
    _poly(
        surf, (224, 108, 252),
        [(cx, cy - rad), (cx + rad, cy), (cx, cy + rad), (cx - rad, cy)],
        ow, (68, 22, 92),
    )
    pygame.draw.circle(surf, (255, 222, 255), (_r(cx), _r(cy)), max(2, _r(rad * 0.42)))
    pygame.draw.circle(surf, (255, 255, 255), (_r(cx - rad * 0.14), _r(cy - rad * 0.18)), max(1, _r(rad * 0.18)))


def _draw_shulker_box(surf: pygame.Surface, rect: pygame.Rect, s: float, ow: int) -> None:
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    _rect(surf, (152, 102, 174), rect, ow, max(1, _r(1.5 * s)))
    # 3D shell top cap highlight & vertical rib lines
    pygame.draw.rect(surf, (194, 146, 214), pygame.Rect(x + 2, y + 2, max(2, w - 4), max(2, _r(h * 0.20))))
    for fx in (0.28, 0.72):
        lx = _r(x + w * fx)
        pygame.draw.line(surf, (112, 66, 134), (lx, y + 2), (lx, y + h - 2), 1)
    # Lid seam & peeking glowing eyes
    mid_y = _r(y + h * 0.46)
    pygame.draw.line(surf, (92, 52, 112), (x + 1, mid_y), (x + w - 1, mid_y), max(1, _r(1.2 * s)))
    pygame.draw.rect(surf, (242, 232, 198), pygame.Rect(_r(x + w * 0.22), mid_y - 2, max(2, _r(w * 0.56)), max(2, _r(h * 0.24))))
    pygame.draw.circle(surf, (24, 18, 26), (_r(x + w * 0.36), mid_y), max(1, _r(0.9 * s)))
    pygame.draw.circle(surf, (24, 18, 26), (_r(x + w * 0.64), mid_y), max(1, _r(0.9 * s)))


_NON_GROUNDED_OBSTACLES = frozenset({
    "branch", "floating_platform", "dripstone", "glow_vine",
    "frozen_icicle", "water_pit", "lava_pool", "broken_bridge", "shadow",
})


def draw_modern_obstacle(
    surf: pygame.Surface,
    kind: str,
    rect: pygame.Rect,
    scale: float,
    anim_time: float = 0.0,
) -> None:
    """Draw a distinct, cel-outlined cartoon obstacle inside `rect`."""
    ow = _ow(scale)
    if kind not in _NON_GROUNDED_OBSTACLES and rect.width >= 6 and rect.height >= 6:
        sh_h = max(2, _r(3.2 * scale))
        sh = pygame.Surface((rect.width + 6, sh_h + 2), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (16, 18, 22, 95), sh.get_rect())
        surf.blit(sh, (rect.x - 3, rect.bottom - sh_h // 2 - 1))
    if kind == "cactus":
        _draw_cactus(surf, rect, scale, ow)
    elif kind == "fallen_tree":
        _draw_fallen_tree(surf, rect, scale, ow, midnight=False)
    elif kind == "fallen_branch":
        _draw_fallen_tree(surf, rect, scale, ow, midnight=True)
    elif kind == "bamboo_cluster":
        _draw_bamboo_cluster(surf, rect, scale, ow)
    elif kind == "sandstone_block":
        _draw_sandstone_block(surf, rect, scale, ow)
    elif kind == "snow_drift":
        _draw_snow_drift(surf, rect, scale, ow)
    elif kind == "ice_spike":
        _draw_ice_spike(surf, rect, scale, ow)
    elif kind == "terracotta_pillar":
        _draw_terracotta_pillar(surf, rect, scale, ow)
    elif kind == "acacia_log":
        _draw_acacia_log(surf, rect, scale, ow)
    elif kind == "nether_brick":
        _draw_nether_brick(surf, rect, scale, ow)
    elif kind == "magma_block":
        _draw_magma_block(surf, rect, scale, ow, anim_time)
    elif kind == "lava_pool":
        _draw_lava_pool(surf, rect, scale, ow, anim_time)
    elif kind == "dripstone":
        _draw_dripstone(surf, rect, scale, ow, anim_time)
    elif kind == "glow_vine":
        _draw_glow_vine(surf, rect, scale, ow, anim_time)
    elif kind == "frozen_icicle":
        _draw_frozen_icicle(surf, rect, scale, ow)
    elif kind == "end_crystal":
        _draw_end_crystal(surf, rect, scale, ow, anim_time)
    elif kind == "shulker_box":
        _draw_shulker_box(surf, rect, scale, ow)
    elif kind == "log":
        _draw_log(surf, rect, scale, ow)
    elif kind == "rock":
        _draw_rock(surf, rect, scale, ow)
    elif kind == "branch":
        _draw_branch(surf, rect, scale, ow)
    elif kind == "fence":
        _draw_fence(surf, rect, scale, ow)
    elif kind == "haystack":
        _draw_haystack(surf, rect, scale, ow)
    elif kind == "cart":
        _draw_cart(surf, rect, scale, ow)
    elif kind == "root":
        _draw_root(surf, rect, scale, ow)
    elif kind == "floating_platform":
        _draw_floating_platform(surf, rect, scale, ow, anim_time)
    elif kind == "water_pit":
        _draw_water_pit(surf, rect, scale, ow, anim_time)
    elif kind == "poison_plant":
        _draw_poison_plant(surf, rect, scale, ow, anim_time)
    elif kind == "broken_bridge":
        _draw_broken_bridge(surf, rect, scale, ow)
    elif kind == "barrel":
        _draw_barrel(surf, rect, scale, ow)
    elif kind == "crate":
        _draw_crate(surf, rect, scale, ow)
    elif kind == "shadow":
        _draw_shadow(surf, rect, scale, ow, anim_time)
    else:
        _rect(surf, (132, 92, 58), rect, ow, max(1, _r(2 * scale)))


def render_classic16_obstacle(kind: str, logical_w: int, logical_h: int) -> pygame.Surface:
    """Render a crisp 16-bit cel-pixel sprite surface at ~2x logical obstacle resolution."""
    scale = 2.0
    sw = max(12, int(round(logical_w * scale)))
    sh = max(12, int(round(logical_h * scale)))
    surf = pygame.Surface((sw + 4, sh + 4), pygame.SRCALPHA)
    draw_modern_obstacle(surf, kind, pygame.Rect(2, 2, sw, sh), scale=1.55, anim_time=0.0)
    return surf
