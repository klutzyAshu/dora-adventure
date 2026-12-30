"""Display mode manager: fullscreen/windowed, supported resolutions, safe fallback."""
from __future__ import annotations

from typing import List, Tuple

import pygame

from dora import settings


class DisplayManager:
    """Safely manages display modes without ever crashing on unsupported sizes."""

    def __init__(self, initial_size: Tuple[int, int] = (settings.DEFAULT_WINDOW_WIDTH, settings.DEFAULT_WINDOW_HEIGHT)) -> None:
        self.current_size: Tuple[int, int] = initial_size
        self.fullscreen: bool = False
        self.fps_limit: int = 60
        self.supported_resolutions: List[Tuple[int, int]] = self._query_resolutions()
        self.last_message: str = ""

    def _query_resolutions(self) -> List[Tuple[int, int]]:
        fallback = [(960, 540), (1280, 720), (640, 360)]
        try:
            modes = pygame.display.list_modes()
            if not modes or modes == -1:
                return fallback
            filtered = [tuple(m) for m in modes if m[0] >= 640 and m[1] >= 360]
            if not filtered:
                return fallback
            # Prefer common 16:9 friendly sizes plus top native modes
            unique = []
            for m in filtered:
                if m not in unique:
                    unique.append(m)
            if (960, 540) not in unique:
                unique.insert(0, (960, 540))
            return unique[:8]
        except Exception:
            return fallback

    def apply(
        self,
        size: Tuple[int, int],
        fullscreen: bool,
        fps_limit: int = 60,
    ) -> Tuple[pygame.Surface, bool, str]:
        """Switch display mode safely, rolling back on failure."""
        self.fps_limit = fps_limit if fps_limit in (30, 60, 120, 0) else 60
        prev_size = self.current_size
        prev_fs = self.fullscreen
        flags = pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE
        try:
            surf = pygame.display.set_mode(size, flags)
            self.current_size = tuple(surf.get_size())
            self.fullscreen = fullscreen
            self.last_message = ""
            return surf, True, "Display updated."
        except Exception as exc:
            # Roll back to previous working mode
            try:
                prev_flags = pygame.FULLSCREEN if prev_fs else pygame.RESIZABLE
                surf = pygame.display.set_mode(prev_size, prev_flags)
            except Exception:
                surf = pygame.display.set_mode((settings.DEFAULT_WINDOW_WIDTH, settings.DEFAULT_WINDOW_HEIGHT))
            self.current_size = prev_size
            self.fullscreen = prev_fs
            msg = f"Display mode failed ({exc}). Reverted."
            self.last_message = msg
            return surf, False, msg
