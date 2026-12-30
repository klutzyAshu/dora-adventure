"""Refined modern cartoon and 16-bit cel-pixel renderers for Dora and the Fox."""
from __future__ import annotations

import math
from typing import List, Tuple

import pygame

Color = Tuple[int, int, int]
OUTLINE: Color = (28, 16, 22)
FOX_OUTLINE: Color = (26, 14, 18)


def _r(val: float) -> int:
    return int(round(val))


def _outline_w(s: float) -> int:
    return max(1, int(round(0.95 * s)))


def _draw_outlined_ellipse(
    surf: pygame.Surface,
    color: Color,
    rect: Tuple[float, float, float, float],
    outline: Color,
    width: int,
) -> None:
    rc = pygame.Rect(_r(rect[0]), _r(rect[1]), max(2, _r(rect[2])), max(2, _r(rect[3])))
    pygame.draw.ellipse(surf, color, rc)
    pygame.draw.ellipse(surf, outline, rc, width)


def _draw_outlined_rect(
    surf: pygame.Surface,
    color: Color,
    rect: Tuple[float, float, float, float],
    outline: Color,
    width: int,
    radius: int,
) -> None:
    rc = pygame.Rect(_r(rect[0]), _r(rect[1]), max(2, _r(rect[2])), max(2, _r(rect[3])))
    pygame.draw.rect(surf, color, rc, border_radius=radius)
    pygame.draw.rect(surf, outline, rc, width, border_radius=radius)


def _draw_outlined_poly(
    surf: pygame.Surface,
    color: Color,
    pts: List[Tuple[float, float]],
    outline: Color,
    width: int,
) -> None:
    ipts = [(_r(px), _r(py)) for px, py in pts]
    pygame.draw.polygon(surf, color, ipts)
    pygame.draw.polygon(surf, outline, ipts, width)


def _draw_capsule_limb(
    surf: pygame.Surface,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    thickness: float,
    fill: Color,
    outline: Color,
    ow: int,
) -> None:
    w_outer = max(2, _r(thickness + ow * 2))
    w_inner = max(1, _r(thickness))
    r_outer = max(1, _r(w_outer * 0.5))
    r_inner = max(1, _r(w_inner * 0.5))
    ip0 = (_r(p0[0]), _r(p0[1]))
    ip1 = (_r(p1[0]), _r(p1[1]))
    pygame.draw.line(surf, outline, ip0, ip1, w_outer)
    pygame.draw.circle(surf, outline, ip0, r_outer)
    pygame.draw.circle(surf, outline, ip1, r_outer)
    pygame.draw.line(surf, fill, ip0, ip1, w_inner)
    pygame.draw.circle(surf, fill, ip0, r_inner)
    pygame.draw.circle(surf, fill, ip1, r_inner)


def _draw_sneaker(
    surf: pygame.Surface,
    foot_x: float,
    foot_y: float,
    s: float,
    shoe: Color,
    shoe_dark: Color,
    sole: Color,
    outline: Color,
    ow: int,
) -> None:
    # Ankle sock
    _draw_outlined_rect(
        surf, sole, (foot_x - 1.6 * s, foot_y - 3.6 * s, 3.2 * s, 2.0 * s),
        outline, ow, max(1, _r(0.8 * s)),
    )
    # Red upper
    _draw_outlined_ellipse(
        surf, shoe, (foot_x - 2.2 * s, foot_y - 2.4 * s, 5.6 * s, 3.0 * s),
        outline, ow,
    )
    # Shade heel accent
    pygame.draw.arc(
        surf, shoe_dark,
        pygame.Rect(_r(foot_x - 1.9 * s), _r(foot_y - 2.0 * s), max(2, _r(4.8 * s)), max(2, _r(2.4 * s))),
        math.pi, math.tau, max(1, _r(0.8 * s)),
    )
    # Crisp white sole, lace stripes & toe cap
    pygame.draw.line(
        surf, sole,
        (_r(foot_x - 1.7 * s), _r(foot_y + 0.1 * s)),
        (_r(foot_x + 2.8 * s), _r(foot_y + 0.1 * s)),
        max(1, _r(0.95 * s)),
    )
    pygame.draw.line(
        surf, sole,
        (_r(foot_x + 0.2 * s), _r(foot_y - 1.7 * s)),
        (_r(foot_x + 1.4 * s), _r(foot_y - 1.2 * s)),
        max(1, _r(0.65 * s)),
    )
    pygame.draw.circle(surf, sole, (_r(foot_x + 2.5 * s), _r(foot_y - 0.8 * s)), max(1, _r(0.75 * s)))


def _draw_backpack(
    surf: pygame.Surface,
    bx: float,
    by: float,
    s: float,
    bag: Color,
    bag_dark: Color,
    bag_light: Color,
    gold: Color,
    map_yellow: Color,
    outline: Color,
    ow: int,
) -> None:
    # Rolled yellow Map peeking out top pocket
    _draw_outlined_rect(
        surf, map_yellow, (bx + 0.8 * s, by - 2.2 * s, 2.4 * s, 3.4 * s),
        outline, ow, max(1, _r(0.7 * s)),
    )
    # Main purple pack body
    _draw_outlined_rect(
        surf, bag, (bx, by, 5.8 * s, 8.2 * s),
        outline, ow, max(1, _r(1.9 * s)),
    )
    # Bottom shade band
    pygame.draw.rect(
        surf, bag_dark,
        pygame.Rect(_r(bx + 0.7 * s), _r(by + 5.2 * s), max(1, _r(4.4 * s)), max(1, _r(2.2 * s))),
        border_radius=max(1, _r(1.0 * s)),
    )
    # Curved top flap
    _draw_outlined_rect(
        surf, bag_light, (bx - 0.1 * s, by - 0.2 * s, 5.6 * s, 3.6 * s),
        outline, ow, max(1, _r(1.5 * s)),
    )
    # Golden buckle clasp & small front zip pocket
    _draw_outlined_rect(
        surf, gold, (bx + 1.6 * s, by + 2.6 * s, 1.8 * s, 1.4 * s),
        outline, max(1, _r(0.6 * s)), max(1, _r(0.4 * s)),
    )
    pygame.draw.line(
        surf, bag_light,
        (_r(bx + 0.8 * s), _r(by + 5.0 * s)),
        (_r(bx + 4.8 * s), _r(by + 5.0 * s)),
        max(1, _r(0.65 * s)),
    )
    pygame.draw.circle(surf, gold, (_r(bx + 4.4 * s), _r(by + 5.0 * s)), max(1, _r(0.55 * s)))


def _draw_dora_head(
    surf: pygame.Surface,
    hx: float,
    hy: float,
    s: float,
    state: str,
    hair: Color,
    hair_dark: Color,
    hair_hi: Color,
    skin: Color,
    cheek: Color,
    outline: Color,
    ow: int,
    hair_sway: float = 0.0,
) -> None:
    # Back swaying bob hair volume
    back_pts = [
        (hx - 4.8 * s - hair_sway, hy + 2.6 * s),
        (hx - 6.0 * s - hair_sway * 1.4, hy + 0.6 * s),
        (hx - 5.2 * s, hy - 3.6 * s),
        (hx + 0.2 * s, hy - 5.6 * s),
        (hx + 4.4 * s, hy - 3.8 * s),
        (hx + 3.2 * s, hy + 2.8 * s),
        (hx - 1.2 * s, hy + 4.2 * s),
    ]
    _draw_outlined_poly(surf, hair_dark, back_pts, outline, ow)
    pygame.draw.circle(surf, hair, (_r(hx - 1.1 * s), _r(hy - 0.4 * s)), max(2, _r(5.0 * s)))
    pygame.draw.circle(surf, outline, (_r(hx - 1.1 * s), _r(hy - 0.4 * s)), max(2, _r(5.0 * s)), ow)

    # Warm rounded face
    _draw_outlined_ellipse(
        surf, skin, (hx - 3.3 * s, hy - 3.5 * s, 7.8 * s, 7.6 * s),
        outline, ow,
    )

    # Cute side-ear peek
    pygame.draw.circle(surf, skin, (_r(hx - 1.4 * s), _r(hy + 0.7 * s)), max(1, _r(1.1 * s)))

    # Soft cheek blush
    pygame.draw.ellipse(
        surf, cheek,
        pygame.Rect(_r(hx + 0.6 * s), _r(hy + 0.9 * s), max(1, _r(2.0 * s)), max(1, _r(1.1 * s))),
    )

    # Front bangs curved across forehead + glossy highlight
    bang_pts = [
        (hx - 4.0 * s, hy - 0.6 * s),
        (hx - 3.2 * s, hy - 3.8 * s),
        (hx + 0.6 * s, hy - 5.0 * s),
        (hx + 4.1 * s, hy - 3.1 * s),
        (hx + 4.4 * s, hy - 1.0 * s),
        (hx + 2.6 * s, hy - 1.8 * s),
        (hx + 0.6 * s, hy - 1.1 * s),
        (hx - 1.4 * s, hy - 1.9 * s),
    ]
    _draw_outlined_poly(surf, hair, bang_pts, outline, ow)
    pygame.draw.arc(
        surf, hair_hi,
        pygame.Rect(_r(hx - 3.2 * s), _r(hy - 4.3 * s), max(2, _r(6.0 * s)), max(2, _r(3.0 * s))),
        0.35, math.pi - 0.45, max(1, _r(1.0 * s)),
    )

    # Expressive eye (sclera, dark iris, pupil, sparkle glint, lash)
    ex, ey = hx + 2.1 * s, hy - 0.1 * s
    if state == "HIT":
        # Wincing > eye
        pygame.draw.line(surf, outline, (_r(ex - 1.1 * s), _r(ey - 1.0 * s)), (_r(ex + 0.8 * s), _r(ey)), max(1, _r(0.85 * s)))
        pygame.draw.line(surf, outline, (_r(ex - 1.1 * s), _r(ey + 1.0 * s)), (_r(ex + 0.8 * s), _r(ey)), max(1, _r(0.85 * s)))
        pygame.draw.circle(surf, (198, 48, 66), (_r(hx + 2.3 * s), _r(hy + 2.2 * s)), max(1, _r(0.95 * s)))
    else:
        pygame.draw.ellipse(surf, (252, 252, 250), pygame.Rect(_r(ex - 1.3 * s), _r(ey - 1.5 * s), max(2, _r(2.5 * s)), max(2, _r(2.9 * s))))
        pygame.draw.ellipse(surf, (58, 34, 22), pygame.Rect(_r(ex - 0.6 * s), _r(ey - 1.1 * s), max(1, _r(1.7 * s)), max(1, _r(2.2 * s))))
        pygame.draw.circle(surf, (20, 14, 18), (_r(ex + 0.35 * s), _r(ey)), max(1, _r(0.65 * s)))
        pygame.draw.circle(surf, (255, 255, 255), (_r(ex + 0.05 * s), _r(ey - 0.65 * s)), max(1, _r(0.45 * s)))
        # Eyelash / brow curve
        pygame.draw.arc(
            surf, outline,
            pygame.Rect(_r(ex - 1.6 * s), _r(ey - 2.3 * s), max(2, _r(3.2 * s)), max(2, _r(1.8 * s))),
            0.15, math.pi - 0.15, max(1, _r(0.75 * s)),
        )
        # Mouth: cheerful smile or determined grin on slide
        if state == "SLIDE":
            pygame.draw.line(surf, (152, 58, 60), (_r(hx + 1.2 * s), _r(hy + 2.1 * s)), (_r(hx + 3.2 * s), _r(hy + 1.8 * s)), max(1, _r(0.8 * s)))
        else:
            pygame.draw.arc(
                surf, (152, 58, 60),
                pygame.Rect(_r(hx + 0.8 * s), _r(hy + 0.8 * s), max(2, _r(2.8 * s)), max(2, _r(2.0 * s))),
                math.pi + 0.25, math.tau - 0.2, max(1, _r(0.8 * s)),
            )


def draw_modern_dora(
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    scale: float,
    hit_flash: bool = False,
) -> None:
    """Draw Dora with crisp cel-outlined cartoon vector art, depth layers, and expression."""
    s = scale
    ow = _outline_w(s)
    flash = bool(hit_flash)

    skin = (255, 248, 244) if flash else (246, 200, 160)
    skin_dark = (240, 224, 220) if flash else (216, 162, 122)
    shirt = (255, 245, 250) if flash else (238, 86, 148)
    shirt_dark = (232, 210, 220) if flash else (188, 52, 110)
    shirt_hi = (255, 255, 255) if flash else (252, 146, 190)
    shorts = (255, 240, 220) if flash else (248, 148, 48)
    shorts_dark = (230, 205, 180) if flash else (204, 108, 28)
    hair = (255, 240, 236) if flash else (86, 46, 26)
    hair_dark = (225, 208, 204) if flash else (54, 28, 16)
    hair_hi = (255, 252, 248) if flash else (142, 84, 44)
    bag = (242, 230, 255) if flash else (148, 82, 214)
    bag_dark = (210, 196, 232) if flash else (104, 48, 162)
    bag_light = (252, 246, 255) if flash else (188, 128, 242)
    gold = (250, 216, 74)
    map_yellow = (250, 226, 120)
    shoe = (255, 232, 232) if flash else (226, 52, 66)
    shoe_dark = (220, 185, 185) if flash else (168, 30, 44)
    sole = (250, 250, 246)
    cheek = (246, 144, 146)

    if state == "SLIDE":
        # Dynamic low baseball-slide pose fitting halved hitbox
        cx, by = x, bottom_y
        # Motion speed lines trailing behind
        pygame.draw.line(surf, (255, 255, 255), (_r(cx - 17 * s), _r(by - 5 * s)), (_r(cx - 11 * s), _r(by - 5 * s)), max(1, _r(0.8 * s)))
        pygame.draw.line(surf, (255, 255, 255), (_r(cx - 15 * s), _r(by - 2.5 * s)), (_r(cx - 9 * s), _r(by - 2.5 * s)), max(1, _r(0.7 * s)))
        _draw_backpack(surf, cx - 10.5 * s, by - 9.8 * s, s * 0.9, bag, bag_dark, bag_light, gold, map_yellow, OUTLINE, ow)
        # Extended sliding legs
        _draw_capsule_limb(surf, (cx + 1.0 * s, by - 3.6 * s), (cx + 9.2 * s, by - 2.2 * s), 2.5 * s, skin_dark, OUTLINE, ow)
        _draw_sneaker(surf, cx + 10.0 * s, by - 2.2 * s, s * 0.9, shoe, shoe_dark, sole, OUTLINE, ow)
        # Reclined shorts + pink tee
        _draw_outlined_rect(surf, shorts, (cx - 1.5 * s, by - 6.0 * s, 6.2 * s, 4.2 * s), OUTLINE, ow, max(1, _r(1.5 * s)))
        _draw_outlined_rect(surf, shirt, (cx - 6.8 * s, by - 7.8 * s, 7.6 * s, 5.2 * s), OUTLINE, ow, max(1, _r(2.0 * s)))
        # Bracing arm
        _draw_capsule_limb(surf, (cx - 3.2 * s, by - 5.2 * s), (cx + 0.5 * s, by - 2.0 * s), 2.1 * s, skin, OUTLINE, ow)
        # Head tucked forward with trailing hair
        _draw_dora_head(surf, cx - 3.8 * s, by - 9.4 * s, s * 0.95, state, hair, hair_dark, hair_hi, skin, cheek, OUTLINE, ow, hair_sway=2.2 * s)
        return

    phase = (frame_idx % 6) * (math.tau / 6.0)
    if state == "RUN":
        swing = math.sin(phase) * 5.0 * s
        bob = abs(math.cos(phase)) * 1.4 * s
        lean = 1.1 * s
        squash = 1.0
        hair_sway = (1.1 + math.sin(phase * 2.0) * 0.45) * s
    elif state == "JUMP":
        swing = 4.2 * s if frame_idx == 0 else 2.8 * s
        bob = 0.4 * s
        lean = 0.9 * s
        squash = 1.04
        hair_sway = 1.8 * s
    elif state == "FALL":
        swing = -3.4 * s
        bob = 0.0
        lean = -0.3 * s
        squash = 1.0
        hair_sway = 2.1 * s
    elif state == "LAND":
        swing = 0.8 * s
        bob = -1.6 * s
        lean = 1.2 * s
        squash = 0.84
        hair_sway = 0.6 * s
    elif state == "HIT":
        swing = 3.2 * s
        bob = 0.0
        lean = -1.6 * s
        squash = 0.96
        hair_sway = 0.0
    else:
        swing = 0.0
        bob = 0.0
        lean = 0.0
        squash = 1.0
        hair_sway = 0.0

    hip_x, hip_y = x, bottom_y - 8.2 * s * squash - bob
    shoulder_x, shoulder_y = x + lean, bottom_y - 15.2 * s * squash - bob

    # 1. Back arm (shaded)
    b_arm_end = (shoulder_x - swing * 0.85, shoulder_y + 4.8 * s) if state not in ("JUMP", "FALL") else (shoulder_x - 3.6 * s, shoulder_y - 2.6 * s)
    _draw_capsule_limb(surf, (shoulder_x - 0.5 * s, shoulder_y + 0.8 * s), b_arm_end, 2.0 * s, skin_dark, OUTLINE, ow)

    # 2. Back leg (shaded) + sneaker
    b_foot = (hip_x - swing, bottom_y - 1.2 * s - (max(0.0, -swing) * 0.25 if state == "RUN" else 0.0))
    _draw_capsule_limb(surf, (hip_x - 0.7 * s, hip_y), b_foot, 2.4 * s, skin_dark, OUTLINE, ow)
    _draw_sneaker(surf, b_foot[0], b_foot[1] + 0.8 * s, s, shoe_dark, shoe_dark, sole, OUTLINE, ow)

    # 3. Purple backpack with Map & golden buckle
    _draw_backpack(
        surf, shoulder_x - 7.6 * s, shoulder_y - 0.6 * s, s,
        bag, bag_dark, bag_light, gold, map_yellow, OUTLINE, ow,
    )

    # 4. Front leg + sneaker
    f_foot = (hip_x + swing, bottom_y - 1.1 * s - (max(0.0, swing) * 0.25 if state == "RUN" else 0.0))
    _draw_capsule_limb(surf, (hip_x + 0.8 * s, hip_y), f_foot, 2.5 * s, skin, OUTLINE, ow)
    _draw_sneaker(surf, f_foot[0], f_foot[1] + 0.8 * s, s, shoe, shoe_dark, sole, OUTLINE, ow)

    # 5. Cuffed orange shorts
    _draw_outlined_rect(
        surf, shorts, (hip_x - 3.8 * s, hip_y - 1.2 * s, 7.8 * s, 4.0 * s * squash),
        OUTLINE, ow, max(1, _r(1.5 * s)),
    )
    pygame.draw.line(
        surf, shorts_dark,
        (_r(hip_x - 3.0 * s), _r(hip_y + 1.8 * s * squash)),
        (_r(hip_x + 3.0 * s), _r(hip_y + 1.8 * s * squash)),
        max(1, _r(0.8 * s)),
    )

    # 6. Pink explorer shirt with shading, collar, and backpack strap
    _draw_outlined_rect(
        surf, shirt, (shoulder_x - 4.3 * s, shoulder_y - 0.4 * s, 8.8 * s, 7.6 * s * squash),
        OUTLINE, ow, max(1, _r(2.4 * s)),
    )
    pygame.draw.rect(
        surf, shirt_dark,
        pygame.Rect(_r(shoulder_x - 3.4 * s), _r(shoulder_y + 4.8 * s * squash), max(2, _r(7.0 * s)), max(1, _r(1.6 * s))),
        border_radius=max(1, _r(0.8 * s)),
    )
    pygame.draw.line(
        surf, shirt_hi,
        (_r(shoulder_x - 2.2 * s), _r(shoulder_y + 0.8 * s)),
        (_r(shoulder_x + 2.6 * s), _r(shoulder_y + 0.8 * s)),
        max(1, _r(0.9 * s)),
    )
    # Backpack strap across shoulder
    pygame.draw.line(
        surf, bag_light,
        (_r(shoulder_x - 2.4 * s), _r(shoulder_y + 0.2 * s)),
        (_r(shoulder_x - 0.5 * s), _r(shoulder_y + 6.0 * s * squash)),
        max(1, _r(1.3 * s)),
    )

    # 7. Head & expressive face
    _draw_dora_head(
        surf, shoulder_x + 0.7 * s, shoulder_y - 4.5 * s, s,
        state, hair, hair_dark, hair_hi, skin, cheek, OUTLINE, ow, hair_sway=hair_sway,
    )

    # 8. Front arm swinging dynamically with short pink sleeve & yellow explorer bracelet
    f_arm_end = (shoulder_x + swing * 0.85, shoulder_y + 4.8 * s) if state not in ("JUMP", "FALL") else (shoulder_x + 4.8 * s, shoulder_y - 3.2 * s)
    _draw_capsule_limb(surf, (shoulder_x + 0.9 * s, shoulder_y + 1.0 * s), f_arm_end, 2.1 * s, skin, OUTLINE, ow)
    bx_w = shoulder_x + 0.9 * s + (f_arm_end[0] - (shoulder_x + 0.9 * s)) * 0.76
    by_w = shoulder_y + 1.0 * s + (f_arm_end[1] - (shoulder_y + 1.0 * s)) * 0.76
    pygame.draw.circle(surf, gold, (_r(bx_w), _r(by_w)), max(1, _r(1.35 * s)))
    pygame.draw.circle(surf, (78, 178, 248), (_r(bx_w), _r(by_w)), max(1, _r(0.75 * s)))
    pygame.draw.circle(surf, shirt, (_r(shoulder_x + 1.1 * s), _r(shoulder_y + 1.2 * s)), max(1, _r(1.8 * s)))
    pygame.draw.circle(surf, OUTLINE, (_r(shoulder_x + 1.1 * s), _r(shoulder_y + 1.2 * s)), max(1, _r(1.8 * s)), ow)


def draw_modern_fox(
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    scale: float,
) -> None:
    """Draw the mysterious chasing fox with cel-outlined vector art, 4-leg gallop, and spirit glow."""
    s = scale
    ow = _outline_w(s)
    cx, by = x, bottom_y

    fur = (230, 100, 32)
    fur_hi = (248, 152, 58)
    fur_dark = (168, 56, 18)
    dorsal = (138, 42, 16)
    cream = (250, 236, 202)
    cream_dark = (220, 194, 152)
    sock = (32, 24, 34)
    is_fierce = state in ("snarl", "lunge")
    eye_col = (240, 48, 58) if is_fierce else (252, 224, 62)

    phase = (frame_idx % 4) * (math.tau / 4.0)
    if state == "run":
        bob = math.sin(phase) * 1.4 * s
        stride = math.sin(phase) * 4.6 * s
        tail_wave = math.sin(phase - 0.8) * 2.8 * s
        lean = 0.0
    elif state == "lunge":
        bob = -0.8 * s
        stride = 5.4 * s
        tail_wave = -1.6 * s
        lean = 3.2 * s
    elif state == "snarl":
        bob = 0.5 * s
        stride = 2.0 * s
        tail_wave = math.sin(frame_idx * 2.0) * 1.8 * s
        lean = 1.4 * s
    else:  # hop
        bob = -1.0 * s
        stride = 3.2 * s
        tail_wave = -2.2 * s
        lean = 1.2 * s

    # Subtle spirit-fox ember wisps when snarling/lunging
    if is_fierce:
        aura = pygame.Surface((max(10, _r(46 * s)), max(10, _r(28 * s))), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (255, 86, 42, 52), aura.get_rect())
        surf.blit(aura, (_r(cx - 20 * s), _r(by - 20 * s)))

    # 1. Bushy curved tail with warm stripe and fluffy cream tip
    tail_pts = [
        (cx - 7.5 * s, by - 7.8 * s + bob),
        (cx - 12.5 * s, by - 12.2 * s + tail_wave * 0.7),
        (cx - 18.8 * s, by - 12.8 * s + tail_wave),
        (cx - 21.0 * s, by - 9.6 * s + tail_wave),
        (cx - 17.5 * s, by - 6.6 * s + tail_wave * 0.8),
        (cx - 12.0 * s, by - 4.8 * s + bob),
    ]
    _draw_outlined_poly(surf, fur, tail_pts, FOX_OUTLINE, ow)
    tail_tip_pts = [
        (cx - 15.6 * s, by - 12.4 * s + tail_wave * 0.9),
        (cx - 18.8 * s, by - 12.8 * s + tail_wave),
        (cx - 21.0 * s, by - 9.6 * s + tail_wave),
        (cx - 17.6 * s, by - 6.8 * s + tail_wave * 0.8),
        (cx - 15.8 * s, by - 9.2 * s + tail_wave * 0.9),
    ]
    pygame.draw.polygon(surf, cream, [(_r(px), _r(py)) for px, py in tail_tip_pts])
    pygame.draw.line(
        surf, fur_hi,
        (_r(cx - 8.8 * s), _r(by - 8.8 * s + bob)),
        (_r(cx - 15.2 * s), _r(by - 11.4 * s + tail_wave * 0.85)),
        max(1, _r(1.1 * s)),
    )
    pygame.draw.polygon(surf, FOX_OUTLINE, [(_r(px), _r(py)) for px, py in tail_pts], ow)

    # 2. Far legs (shaded russet + dark charcoal socks)
    _draw_capsule_limb(surf, (cx - 5.2 * s, by - 6.6 * s + bob), (cx - 7.0 * s + stride * 0.7, by - 1.2 * s), 2.1 * s, fur_dark, FOX_OUTLINE, ow)
    pygame.draw.circle(surf, sock, (_r(cx - 7.0 * s + stride * 0.7), _r(by - 1.1 * s)), max(1, _r(1.3 * s)))
    _draw_capsule_limb(surf, (cx + 4.4 * s + lean, by - 6.4 * s + bob), (cx + 6.4 * s - stride * 0.7 + lean, by - 1.2 * s), 2.0 * s, fur_dark, FOX_OUTLINE, ow)
    pygame.draw.circle(surf, sock, (_r(cx + 6.4 * s - stride * 0.7 + lean), _r(by - 1.1 * s)), max(1, _r(1.3 * s)))

    # 3. Sleek arched body + dorsal stripe + cream underbelly
    _draw_outlined_ellipse(surf, fur, (cx - 9.2 * s, by - 11.4 * s + bob, 18.0 * s, 7.6 * s), FOX_OUTLINE, ow)
    pygame.draw.arc(
        surf, dorsal,
        pygame.Rect(_r(cx - 8.4 * s), _r(by - 11.0 * s + bob), max(2, _r(16.0 * s)), max(2, _r(4.4 * s))),
        0.2, math.pi - 0.25, max(1, _r(1.5 * s)),
    )
    pygame.draw.arc(
        surf, fur_hi,
        pygame.Rect(_r(cx - 6.8 * s), _r(by - 10.6 * s + bob), max(2, _r(12.8 * s)), max(2, _r(3.2 * s))),
        0.4, math.pi - 0.4, max(1, _r(0.8 * s)),
    )
    pygame.draw.ellipse(surf, cream_dark, pygame.Rect(_r(cx - 2.0 * s), _r(by - 6.6 * s + bob), max(2, _r(9.0 * s)), max(2, _r(2.8 * s))))

    # 4. Near legs (bright orange + dark charcoal stockings)
    _draw_capsule_limb(surf, (cx - 4.4 * s, by - 6.8 * s + bob), (cx - 7.8 * s - stride, by - 1.2 * s), 2.2 * s, fur, FOX_OUTLINE, ow)
    pygame.draw.circle(surf, sock, (_r(cx - 7.8 * s - stride), _r(by - 1.1 * s)), max(1, _r(1.4 * s)))
    _draw_capsule_limb(surf, (cx + 4.8 * s + lean, by - 6.4 * s + bob), (cx + 8.0 * s + stride + lean, by - 1.2 * s), 2.2 * s, fur, FOX_OUTLINE, ow)
    pygame.draw.circle(surf, sock, (_r(cx + 8.0 * s + stride + lean), _r(by - 1.1 * s)), max(1, _r(1.4 * s)))

    # 5. Fluffy layered cream chest ruff
    ruff_pts = [
        (cx + 3.2 * s + lean, by - 10.4 * s + bob),
        (cx + 8.6 * s + lean, by - 9.4 * s + bob),
        (cx + 9.4 * s + lean, by - 6.8 * s + bob),
        (cx + 6.4 * s + lean, by - 5.2 * s + bob),
        (cx + 3.4 * s + lean, by - 6.4 * s + bob),
    ]
    _draw_outlined_poly(surf, cream, ruff_pts, FOX_OUTLINE, ow)

    # 6. Sculpted fox head, angled ears, snout & glowing eye
    hx, hy = cx + 8.0 * s + lean, by - 11.4 * s + bob
    ear_tilt = -3.4 * s if is_fierce else 0.0  # ears pin back angrily when snarling/lunging!
    # Far ear
    _draw_outlined_poly(
        surf, fur_dark,
        [(hx - 1.2 * s, hy - 2.6 * s), (hx - 1.2 * s + ear_tilt, hy - 8.2 * s), (hx + 2.2 * s, hy - 2.4 * s)],
        FOX_OUTLINE, ow,
    )
    # Near ear + inner cream tuft + classic dark fox ear tip
    near_ear = [(hx - 3.6 * s, hy - 1.8 * s), (hx - 5.2 * s + ear_tilt, hy - 8.0 * s), (hx - 0.2 * s, hy - 3.0 * s)]
    _draw_outlined_poly(surf, fur, near_ear, FOX_OUTLINE, ow)
    pygame.draw.polygon(
        surf, sock,
        [(_r(hx - 4.7 * s + ear_tilt * 0.82), _r(hy - 6.0 * s)), (_r(hx - 5.2 * s + ear_tilt), _r(hy - 8.0 * s)), (_r(hx - 3.4 * s + ear_tilt * 0.65), _r(hy - 6.3 * s))],
    )
    pygame.draw.polygon(
        surf, cream,
        [(_r(hx - 3.2 * s), _r(hy - 2.6 * s)), (_r(hx - 4.2 * s + ear_tilt * 0.8), _r(hy - 6.0 * s)), (_r(hx - 1.2 * s), _r(hy - 3.2 * s))],
    )

    # Snout / head silhouette
    head_pts = [
        (hx - 4.4 * s, hy - 2.2 * s),
        (hx - 0.8 * s, hy - 4.0 * s),
        (hx + 3.4 * s, hy - 2.4 * s),
        (hx + 7.2 * s, hy - 0.8 * s),
        (hx + 6.4 * s, hy + 1.2 * s),
        (hx + 0.2 * s, hy + 3.2 * s),
        (hx - 4.0 * s, hy + 1.6 * s),
    ]
    _draw_outlined_poly(surf, fur, head_pts, FOX_OUTLINE, ow)
    # White cheek fur tuft & whisker strokes
    pygame.draw.polygon(
        surf, cream,
        [(_r(hx - 3.0 * s), _r(hy + 0.2 * s)), (_r(hx + 4.8 * s), _r(hy + 0.8 * s)), (_r(hx + 0.4 * s), _r(hy + 2.8 * s)), (_r(hx - 3.6 * s), _r(hy + 1.4 * s))],
    )
    pygame.draw.line(surf, fur_hi, (_r(hx + 1.2 * s), _r(hy - 2.9 * s)), (_r(hx + 5.8 * s), _r(hy - 1.3 * s)), max(1, _r(0.8 * s)))
    pygame.draw.line(surf, (196, 174, 138), (_r(hx + 1.6 * s), _r(hy + 1.3 * s)), (_r(hx - 2.2 * s), _r(hy + 2.0 * s)), max(1, _r(0.55 * s)))
    # Nose
    pygame.draw.ellipse(surf, sock, pygame.Rect(_r(hx + 5.8 * s), _r(hy - 1.8 * s), max(2, _r(2.4 * s)), max(1, _r(1.8 * s))))
    pygame.draw.circle(surf, (220, 220, 232), (_r(hx + 6.8 * s), _r(hy - 1.2 * s)), max(1, _r(0.45 * s)))

    # Glowing slanted eye + subtle halo
    eye_glow = pygame.Surface((max(4, _r(6 * s)), max(4, _r(6 * s))), pygame.SRCALPHA)
    pygame.draw.circle(eye_glow, (*eye_col, 95), (eye_glow.get_width() // 2, eye_glow.get_height() // 2), max(2, _r(2.8 * s)))
    surf.blit(eye_glow, (_r(hx + 0.8 * s - eye_glow.get_width() / 2), _r(hy - 1.5 * s - eye_glow.get_height() / 2)))
    eye_pts = [
        (hx - 0.6 * s, hy - 2.3 * s),
        (hx + 2.5 * s, hy - 1.5 * s),
        (hx + 1.4 * s, hy - 0.4 * s),
        (hx - 0.4 * s, hy - 1.1 * s),
    ]
    pygame.draw.polygon(surf, eye_col, [(_r(px), _r(py)) for px, py in eye_pts])
    # Narrow slit pupil for eerie/supernatural look
    pygame.draw.line(surf, (28, 12, 16), (_r(hx + 1.0 * s), _r(hy - 2.0 * s)), (_r(hx + 1.2 * s), _r(hy - 0.6 * s)), max(1, _r(0.65 * s)))

    if is_fierce:
        # Open snarling jaw with crimson mouth & sharp fangs
        jaw_pts = [(hx + 0.8 * s, hy + 1.2 * s), (hx + 6.4 * s, hy + 1.4 * s), (hx + 4.8 * s, hy + 3.6 * s), (hx + 0.4 * s, hy + 2.8 * s)]
        _draw_outlined_poly(surf, (148, 24, 34), jaw_pts, FOX_OUTLINE, ow)
        pygame.draw.polygon(surf, (234, 58, 72), [(_r(hx + 2.0 * s), _r(hy + 2.2 * s)), (_r(hx + 5.8 * s), _r(hy + 2.4 * s)), (_r(hx + 4.6 * s), _r(hy + 3.4 * s))])
        # Upper & lower sharp fangs
        pygame.draw.polygon(surf, (255, 255, 255), [(_r(hx + 2.2 * s), _r(hy + 1.1 * s)), (_r(hx + 2.8 * s), _r(hy + 2.7 * s)), (_r(hx + 3.5 * s), _r(hy + 1.1 * s))])
        pygame.draw.polygon(surf, (255, 255, 255), [(_r(hx + 4.6 * s), _r(hy + 1.2 * s)), (_r(hx + 5.1 * s), _r(hy + 2.6 * s)), (_r(hx + 5.7 * s), _r(hy + 1.3 * s))])


def render_classic16_dora(state: str, frame_idx: int, hit_flash: bool = False) -> pygame.Surface:
    """Render a crisp 16-bit cel-pixel sprite surface for Dora (44x42 pixels, feet at y=39)."""
    surf = pygame.Surface((44, 42), pygame.SRCALPHA)
    draw_modern_dora(surf, 22.0, 39.0, state, frame_idx, scale=1.48, hit_flash=hit_flash)
    return surf


def render_classic16_fox(state: str, frame_idx: int) -> pygame.Surface:
    """Render a crisp 16-bit cel-pixel sprite surface for the Fox (54x32 pixels, feet at y=29)."""
    surf = pygame.Surface((54, 32), pygame.SRCALPHA)
    draw_modern_fox(surf, 27.0, 29.0, state, frame_idx, scale=1.22)
    return surf


def draw_missing_placeholder(
    surf: pygame.Surface, rect: pygame.Rect, color: Tuple[int, int, int] = (200, 80, 180)
) -> None:
    """Safe procedural fallback rectangle for any missing asset."""
    pygame.draw.rect(surf, color, rect)
    pygame.draw.rect(surf, (20, 16, 24), rect, 1)
