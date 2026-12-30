"""Asset loader with caching, 16-bit cel-pixel sprites, Minecraft skins, and safe fallbacks."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings
from dora.sprites import obstacles_art, pixel_art, procedural
from dora.sprites.minecraft_skin import MinecraftSkinManager


class SpriteLoader:
    """Loads optional PNG overrides from assets/, falling back cleanly."""

    def __init__(self, assets_dir: Path = settings.ASSETS_DIR) -> None:
        self.assets_dir = Path(assets_dir)
        self._image_cache: Dict[str, Optional[pygame.Surface]] = {}
        self.dora_pixel: Dict[int, Dict[str, List[pygame.Surface]]] = {}
        self.fox_pixel: Dict[int, Dict[str, List[pygame.Surface]]] = {}
        self.dora_classic16: Dict[Tuple[str, int, bool], pygame.Surface] = {}
        self.fox_classic16: Dict[Tuple[str, int], pygame.Surface] = {}
        self.obstacle_pixel: Dict[Tuple[str, int], pygame.Surface] = {}
        self.obstacle_classic16: Dict[Tuple[str, int, int], pygame.Surface] = {}
        self.mc_skins = MinecraftSkinManager(self.assets_dir / "skins")

    def load_image(self, relative_path: str) -> Optional[pygame.Surface]:
        """Try loading an optional PNG override; return None on missing or error."""
        if relative_path in self._image_cache:
            return self._image_cache[relative_path]
        full = self.assets_dir / relative_path
        if not full.is_file():
            self._image_cache[relative_path] = None
            return None
        try:
            surf = pygame.image.load(str(full)).convert_alpha()
            self._image_cache[relative_path] = surf
            return surf
        except Exception:
            self._image_cache[relative_path] = None
            return None

    def get_dora_frame(self, state: str, frame_idx: int, scale: int = 1) -> pygame.Surface:
        override = self.load_image(f"characters/dora_{state.lower()}_{frame_idx}.png")
        if override is not None:
            return override
        if scale not in self.dora_pixel:
            self.dora_pixel[scale] = pixel_art.build_dora_animations(scale=scale)
        frames = self.dora_pixel[scale].get(state, self.dora_pixel[scale]["RUN"])
        return frames[frame_idx % len(frames)]

    def get_classic16_dora_frame(
        self, state: str, frame_idx: int, hit_flash: bool = False
    ) -> pygame.Surface:
        """Higher-detail 16-bit cel-pixel Dora sprite (44x42, feet at y=39)."""
        override = self.load_image(f"characters/dora_{state.lower()}_{frame_idx}.png")
        if override is not None:
            return override
        key = (state, frame_idx, bool(hit_flash))
        if key not in self.dora_classic16:
            self.dora_classic16[key] = procedural.render_classic16_dora(
                state, frame_idx, hit_flash=bool(hit_flash)
            )
        return self.dora_classic16[key]

    def get_fox_frame(self, state: str, frame_idx: int, scale: int = 1) -> pygame.Surface:
        override = self.load_image(f"fox/fox_{state.lower()}_{frame_idx}.png")
        if override is not None:
            return override
        if scale not in self.fox_pixel:
            self.fox_pixel[scale] = pixel_art.build_fox_animations(scale=scale)
        frames = self.fox_pixel[scale].get(state, self.fox_pixel[scale]["run"])
        return frames[frame_idx % len(frames)]

    def get_classic16_fox_frame(self, state: str, frame_idx: int) -> pygame.Surface:
        """Higher-detail 16-bit cel-pixel Fox sprite (54x32, feet at y=29)."""
        override = self.load_image(f"fox/fox_{state.lower()}_{frame_idx}.png")
        if override is not None:
            return override
        key = (state, frame_idx)
        if key not in self.fox_classic16:
            self.fox_classic16[key] = procedural.render_classic16_fox(state, frame_idx)
        return self.fox_classic16[key]

    def get_obstacle_sprite(self, kind: str, scale: int = 1) -> Optional[pygame.Surface]:
        override = self.load_image(f"obstacles/{kind}.png")
        if override is not None:
            return override
        key = (kind, scale)
        if key in self.obstacle_pixel:
            return self.obstacle_pixel[key]
        entry = pixel_art.OBSTACLE_GRIDS.get(kind)
        if entry is None:
            return None
        grid, pal = entry
        surf = pixel_art.render_grid(grid, pal, scale=scale)
        self.obstacle_pixel[key] = surf
        return surf

    def get_classic16_obstacle_sprite(
        self, kind: str, logical_w: int, logical_h: int
    ) -> pygame.Surface:
        """Higher-detail 16-bit cel-pixel obstacle sprite."""
        override = self.load_image(f"obstacles/{kind}.png")
        if override is not None:
            return override
        key = (kind, logical_w, logical_h)
        if key not in self.obstacle_classic16:
            self.obstacle_classic16[key] = obstacles_art.render_classic16_obstacle(
                kind, logical_w, logical_h
            )
        return self.obstacle_classic16[key]

    def reload_skins(self) -> None:
        self.mc_skins.reload_catalog()

    def clear_cache(self) -> None:
        self._image_cache.clear()
        self.dora_pixel.clear()
        self.fox_pixel.clear()
        self.dora_classic16.clear()
        self.fox_classic16.clear()
        self.obstacle_pixel.clear()
        self.obstacle_classic16.clear()
        self.mc_skins.clear_cache()
