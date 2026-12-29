"""Modern cartoon procedural drawing fallbacks for characters and missing assets."""
from __future__ import annotations

import math
from typing import Tuple

import pygame


def draw_modern_dora(
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    scale: float,
    hit_flash: bool = False,
) -> None:
    """Draw Dora with smooth cartoon vector shapes."""
    s = scale
    bob = math.sin(frame_idx * 1.1) * 1.6 * s if state == "RUN" else 0.0
    if state == "SLIDE":
        # Low sliding silhouette
        cx, cy = int(x), int(bottom_y - 6 * s)
        pygame.draw.ellipse(surf, (146, 84, 212), (cx - 10 * s, cy - 4 * s, 8 * s, 8 * s))
        pygame.draw.ellipse(surf, (236, 86, 146), (cx - 6 * s, cy - 5 * s, 14 * s, 9 * s))
        pygame.draw.rect(surf, (248, 148, 52), (cx + 2 * s, cy - 2 * s, 9 * s, 5 * s), border_radius=max(1, int(2 * s)))
        pygame.draw.circle(surf, (244, 198, 158), (int(cx + 2 * s), int(cy - 6 * s)), max(2, int(4.8 * s)))
        pygame.draw.circle(surf, (78, 42, 26), (int(cx + 1 * s), int(cy - 7 * s)), max(2, int(4.5 * s)))
        pygame.draw.circle(surf, (244, 198, 158), (int(cx + 3 * s), int(cy - 6 * s)), max(2, int(3.2 * s)))
        pygame.draw.circle(surf, (20, 14, 24), (int(cx + 4.5 * s), int(cy - 6.5 * s)), max(1, int(0.9 * s)))
        pygame.draw.ellipse(surf, (222, 54, 64), (cx + 8 * s, cy - 1 * s, 6 * s, 4 * s))
        return

    squash_y = 0.85 if state == "LAND" else 1.0
    cx = x
    by = bottom_y
    skin = (255, 255, 255) if hit_flash else (244, 198, 158)
    shirt = (255, 255, 255) if hit_flash else (236, 86, 146)
    hair = (255, 240, 240) if hit_flash else (78, 42, 26)
    shorts = (248, 148, 52)
    bag = (146, 84, 212)
    shoe = (222, 54, 64)

    # Legs swing
    swing = math.sin(frame_idx * 1.15) * 4.5 * s if state == "RUN" else (3.5 * s if state in ("JUMP", "FALL") else 0.0)
    leg_top_y = by - 8 * s * squash_y + bob
    pygame.draw.line(surf, skin, (cx - 1 * s, leg_top_y), (cx - 2 * s - swing, by - 2 * s), max(2, int(2.6 * s)))
    pygame.draw.line(surf, skin, (cx + 1 * s, leg_top_y), (cx + 2 * s + swing, by - 2 * s), max(2, int(2.6 * s)))
    pygame.draw.ellipse(surf, shoe, (cx - 4.5 * s - swing, by - 3 * s, 5.5 * s, 3 * s))
    pygame.draw.ellipse(surf, shoe, (cx - 0.5 * s + swing, by - 3 * s, 5.5 * s, 3 * s))

    # Backpack
    pygame.draw.rect(surf, bag, (cx - 7.5 * s, by - 16 * s * squash_y + bob, 6 * s, 8 * s * squash_y), border_radius=max(1, int(2 * s)))
    # Shorts
    pygame.draw.rect(surf, shorts, (cx - 4 * s, by - 10 * s * squash_y + bob, 8 * s, 4 * s * squash_y), border_radius=max(1, int(1.5 * s)))
    # Shirt torso
    pygame.draw.rect(surf, shirt, (cx - 4.5 * s, by - 16.5 * s * squash_y + bob, 9 * s, 7.5 * s * squash_y), border_radius=max(1, int(2.5 * s)))
    # Arm
    arm_ang = -swing * 0.8
    pygame.draw.line(surf, skin, (cx + 1 * s, by - 14.5 * s * squash_y + bob), (cx + 4 * s + arm_ang, by - 10.5 * s * squash_y + bob), max(1, int(2 * s)))

    # Head & hair
    hx, hy = int(cx + 0.5 * s), int(by - 20.5 * s * squash_y + bob)
    pygame.draw.circle(surf, hair, (hx - int(0.8 * s), hy - int(0.5 * s)), max(2, int(5.4 * s)))
    pygame.draw.circle(surf, skin, (hx + int(0.6 * s), hy + int(0.2 * s)), max(2, int(4.4 * s)))
    # Bangs
    pygame.draw.arc(surf, hair, (hx - 5 * s, hy - 5.5 * s, 10 * s, 7 * s), 0.1, math.pi - 0.2, max(2, int(2.6 * s)))
    # Eye
    pygame.draw.circle(surf, (20, 14, 24), (hx + int(2.6 * s), hy - int(0.2 * s)), max(1, int(1.0 * s)))
    pygame.draw.circle(surf, (255, 255, 255), (hx + int(2.9 * s), hy - int(0.5 * s)), max(1, int(0.4 * s)))
    # Smile / hurt
    if state == "HIT":
        pygame.draw.circle(surf, (200, 40, 60), (hx + int(2.6 * s), hy + int(2.0 * s)), max(1, int(1.0 * s)))
    else:
        pygame.draw.arc(surf, (150, 60, 60), (hx + int(0.5 * s), hy + int(0.6 * s), 3.6 * s, 2.6 * s), math.pi, 2 * math.pi, max(1, int(0.9 * s)))


def draw_modern_fox(
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    scale: float,
) -> None:
    """Draw the mysterious chasing fox with smooth cartoon shapes."""
    s = scale
    cx, by = x, bottom_y
    bob = math.sin(frame_idx * 1.6) * 1.4 * s if state == "run" else 0.0
    lunge_lean = 3.0 * s if state == "lunge" else 0.0
    fur = (226, 98, 32)
    dark = (162, 56, 20)
    cream = (248, 232, 196)
    eye_col = (232, 48, 56) if state in ("snarl", "lunge") else (250, 224, 62)

    # Bushy tail
    tail_wave = math.sin(frame_idx * 1.8) * 2.5 * s
    tail_pts = [
        (cx - 8 * s, by - 7 * s + bob),
        (cx - 17 * s, by - 12 * s + tail_wave),
        (cx - 19 * s, by - 8 * s + tail_wave),
        (cx - 11 * s, by - 4 * s + bob),
    ]
    pygame.draw.polygon(surf, fur, tail_pts)
    pygame.draw.circle(surf, cream, (int(cx - 17.5 * s), int(by - 10 * s + tail_wave)), max(2, int(2.6 * s)))

    # Legs
    stride = math.sin(frame_idx * 1.7) * 4 * s if state == "run" else 2 * s
    pygame.draw.line(surf, dark, (cx - 5 * s, by - 6 * s + bob), (cx - 7 * s - stride, by - 1 * s), max(2, int(2.2 * s)))
    pygame.draw.line(surf, fur, (cx + 4 * s + lunge_lean, by - 6 * s + bob), (cx + 6 * s + stride + lunge_lean, by - 1 * s), max(2, int(2.2 * s)))

    # Body
    pygame.draw.ellipse(surf, fur, (cx - 9 * s, by - 11 * s + bob, 18 * s, 7.5 * s))
    pygame.draw.ellipse(surf, cream, (cx + 1 * s, by - 9 * s + bob, 7 * s, 4.5 * s))

    # Head
    hx, hy = cx + 8 * s + lunge_lean, by - 11 * s + bob
    pygame.draw.polygon(surf, fur, [(hx - 3 * s, hy - 3 * s), (hx + 6 * s, hy - 1 * s), (hx - 2 * s, hy + 4 * s)])
    # Ears
    pygame.draw.polygon(surf, fur, [(hx - 3 * s, hy - 2 * s), (hx - 5 * s, hy - 7.5 * s), (hx, hy - 3 * s)])
    pygame.draw.polygon(surf, fur, [(hx - 0.5 * s, hy - 2.5 * s), (hx + 0.5 * s, hy - 7.5 * s), (hx + 2.5 * s, hy - 2 * s)])
    # Nose & glowing eye
    pygame.draw.circle(surf, (20, 14, 20), (int(hx + 6 * s), int(hy - 0.8 * s)), max(1, int(1.2 * s)))
    pygame.draw.circle(surf, eye_col, (int(hx + 1.2 * s), int(hy - 1.5 * s)), max(1, int(1.3 * s)))

    if state in ("snarl", "lunge"):
        # Fangs
        pygame.draw.polygon(surf, (250, 250, 250), [(hx + 1 * s, hy + 1.5 * s), (hx + 2.2 * s, hy + 3.6 * s), (hx + 3.4 * s, hy + 1.5 * s)])
        pygame.draw.line(surf, (220, 44, 52), (hx, hy + 1.5 * s), (hx + 5 * s, hy + 1.8 * s), max(1, int(1.2 * s)))


def draw_missing_placeholder(
    surf: pygame.Surface, rect: pygame.Rect, color: Tuple[int, int, int] = (200, 80, 180)
) -> None:
    """Safe procedural fallback rectangle for any missing asset."""
    pygame.draw.rect(surf, color, rect)
    pygame.draw.rect(surf, (20, 16, 24), rect, 1)
