"""Game state machine and core controller orchestration for Dora's Adventure."""
from __future__ import annotations

import random
from typing import Any, List, Tuple

import pygame

from dora import gameplay, menus, renderer, settings, settings_menu, ui
from dora.audio import AudioManager
from dora.background import BackgroundRenderer
from dora.collectibles import CollectibleManager
from dora.display_manager import DisplayManager
from dora.fox import Fox
from dora.graphics_manager import GraphicsManager
from dora.obstacles import ObstacleSpawner
from dora.particles import ParticlePool
from dora.player import Player
from dora.powerups import PowerUpManager
from dora.save_system import SaveSystem
from dora.settings_manager import SettingsManager
from dora.sprites.loader import SpriteLoader
from dora.stages import STAGES, get_stage

SETTINGS_TABS = settings_menu.SETTINGS_TABS


class Game:
    """Central game controller coordinating state, input, simulation, and UI."""

    STATE_MENU = "MENU"
    STATE_SKINS = "SKINS"
    STATE_STAGE_SELECT = "STAGE_SELECT"
    STATE_HOW_TO = "HOW_TO"
    STATE_SETTINGS = "SETTINGS"
    STATE_PLAYING = "PLAYING"
    STATE_PAUSED = "PAUSED"
    STATE_GAME_OVER = "GAME_OVER"
    STATE_STAGE_INTRO = "STAGE_INTRO"

    def __init__(self, screen: pygame.Surface, windowed: bool = True, low_end: bool = False) -> None:
        self.screen = screen
        self.windowed = windowed
        self.low_end = low_end
        self.running = True
        self.state = self.STATE_MENU
        self.return_state = self.STATE_MENU

        self.settings_mgr = SettingsManager()
        self.display_mgr = DisplayManager(screen.get_size())
        self.save_sys = SaveSystem()
        self.audio = AudioManager()
        self.sprites = SpriteLoader()
        self.gfx = GraphicsManager(self.settings_mgr.get("graphics", "mode"))
        self.bg = BackgroundRenderer(self.sprites)
        self.particles = ParticlePool()
        self.fonts = ui.FontBank()
        self.fader = ui.TransitionFader(0.25)

        self.player = Player()
        self.fox = Fox()
        self.spawner = ObstacleSpawner()
        self.collectibles = CollectibleManager()
        self.powerups = PowerUpManager()

        # Sync live systems from saved settings
        self.input_mgr = self.settings_mgr.saved_keybindings
        self._apply_live_settings(resize_display=False)

        # Run state
        self._biome_bag: List[int] = []
        self.stage_index = gameplay.draw_next_random_biome(self)
        self.biomes_visited = 0
        self.next_biome_m = settings.BIOME_SEGMENT_M
        self.biome_slowdown_timer = 0.0
        self.loop_count = 0
        self.stage_diff_mult = 1.0
        self.score = 0.0
        self.distance_px = 0.0
        self.elapsed = 0.0
        self.scroll_speed = 120.0
        self.coins_this_run = 0
        self.boost_charge = 0
        self.boost_timer = 0.0
        self.high_score = self.save_sys.high_score
        self.new_record = False
        self.catch_flash = 0.0
        self.shake_timer = 0.0
        self.stage_intro_timer = 0.0
        self.stage_intro_duration = 2.5
        self.game_over_timer = 0.0
        self.fps = 60.0
        self._last_dt = 1.0 / 60.0
        self.status_banner = ""
        self.status_banner_timer = 0.0
        self._last_step_frame = -1
        self._ambient_timer = 4.0

        # Menu navigation & smooth UI animation state
        self.menu_idx = 0
        self.menu_anim_time = 0.0
        self.menu_hover_t: List[float] = [0.0] * 6
        self.menu_pressed_idx: int = -1
        self.skins_row = 0
        self.stage_sel_idx = 0
        self._stage_scroll = 0
        self.pause_idx = 0
        self.gameover_idx = 0
        self.settings_tab = 0
        self.settings_row = 0
        self.settings_scroll = 0
        self._visible_row_indices: List[int] = []
        self._stage_visible_indices: List[int] = []
        self._btn_rects: List[pygame.Rect] = []
        self._tab_rects: List[pygame.Rect] = []
        self._row_rects: List[pygame.Rect] = []
        self._footer_rects: List[pygame.Rect] = []
        self._boost_btn_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._skin_btn_rects: List[pygame.Rect] = []

        self.audio.play_music(get_stage(self.stage_index).music_id)

    def _apply_live_settings(self, resize_display: bool = True) -> None:
        g = self.settings_mgr.saved["graphics"]
        a = self.settings_mgr.saved["audio"]
        d = self.settings_mgr.saved["display"]
        acc = self.settings_mgr.saved["accessibility"]
        self.gfx.set_mode(g["mode"])
        self.gfx.crt_enabled = bool(g["crt"])
        self.gfx.scanline_intensity = float(g["scanline_intensity"]) / 100.0
        self.gfx.pixel_perfect = bool(g["pixel_perfect"] and d["pixel_perfect"])
        self.gfx.particles_enabled = bool(g["particles"])
        self.gfx.screen_shake_enabled = bool(g["screen_shake"] and not acc["disable_shake"])
        self.gfx.flicker_enabled = bool(g["flicker"])
        self.audio.apply_settings(a)
        self.display_mgr.fps_limit = int(d["fps_limit"])
        self.input_mgr = self.settings_mgr.saved_keybindings
        if resize_display:
            size = tuple(d["resolution"])
            fs = bool(d["fullscreen"])
            surf, ok, msg = self.display_mgr.apply(size, fs, int(d["fps_limit"]))
            self.screen = surf
            if not ok:
                self._show_status(msg)
                self.settings_mgr.saved["display"]["resolution"] = list(self.display_mgr.current_size)
                self.settings_mgr.saved["display"]["fullscreen"] = self.display_mgr.fullscreen
                self.settings_mgr.working["display"]["resolution"] = list(self.display_mgr.current_size)
                self.settings_mgr.working["display"]["fullscreen"] = self.display_mgr.fullscreen

    def _show_status(self, msg: str, dur: float = 2.4) -> None:
        self.status_banner = msg
        self.status_banner_timer = dur

    def _set_state(self, new_state: str, fade: bool = True) -> None:
        self.state = new_state
        if new_state == self.STATE_MENU:
            self.menu_anim_time = 0.0
            self.menu_pressed_idx = -1
        if fade:
            self.fader.trigger(self.settings_mgr.get("accessibility", "reduced_motion"))
        self.audio.play_sfx("ui_click", "ui")

    def start_new_run(self, start_stage_index: int | None = None) -> None:
        self.player.reset()
        self.fox.reset()
        self.spawner.reset()
        self.collectibles.reset()
        self.powerups.reset()
        self.particles.reset()
        self.bg.reset()
        self.input_mgr.clear_state()
        if start_stage_index is None:
            chosen_idx = gameplay.draw_next_random_biome(self, exclude=self.stage_index)
            stage = get_stage(chosen_idx)
            self.save_sys.unlock_stage(stage.index)
        else:
            stage = get_stage(start_stage_index)
            # Refill shuffle bag excluding chosen biome so next transition is fresh
            self._biome_bag = [i for i in range(len(STAGES)) if i != stage.index]
            random.shuffle(self._biome_bag)
        self.stage_index = stage.index
        self.biomes_visited = 0
        self.next_biome_m = settings.BIOME_SEGMENT_M
        self.biome_slowdown_timer = 0.0
        self.loop_count = 0
        self.stage_diff_mult = 1.0
        self.score = 0.0
        self.distance_px = 0.0
        self.elapsed = 0.0
        self.catch_flash = 0.0
        self.shake_timer = 0.0
        self.coins_this_run = 0
        self.boost_charge = 0
        self.boost_timer = 0.0
        self.new_record = False
        self.game_over_timer = 0.0
        diff = settings.DIFFICULTIES[self.settings_mgr.get("gameplay", "difficulty")]
        spd_mult = settings.GAME_SPEEDS[self.settings_mgr.get("gameplay", "game_speed")]
        self.scroll_speed = diff["start_speed"] * spd_mult
        self.audio.play_music(stage.music_id)
        self._begin_stage_intro()

    def _begin_stage_intro(self) -> None:
        """Show a non-blocking biome banner while keeping active play seamless."""
        self.stage_intro_timer = self.stage_intro_duration
        self.state = self.STATE_PLAYING
        self.audio.play_sfx("stage_transition", "sfx")

    def force_distance(self, distance_m: float) -> None:
        """Test/debug hook to jump directly to any distance and trigger stage progression."""
        self.distance_px = max(0.0, distance_m * settings.PIXELS_PER_METER)
        gameplay.check_stage_progression(self)

    def activate_special_boost(self) -> bool:
        """Spend 20 boost-charge points (coins stay untouched!) to launch Turbo Boost."""
        return gameplay.activate_special_boost(self)

    def _to_render_pos(self, win_pos: Tuple[int, int]) -> Tuple[int, int]:
        rw, rh = self.gfx.get_render_surface(self.screen.get_size()).get_size()
        ww, wh = self.screen.get_size()
        return (int(win_pos[0] * rw / max(1, ww)), int(win_pos[1] * rh / max(1, wh)))

    # --- Event handling ---
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.VIDEORESIZE and not self.display_mgr.fullscreen:
            nw, nh = max(320, int(event.w)), max(180, int(event.h))
            try:
                self.screen = pygame.display.set_mode((nw, nh), pygame.RESIZABLE)
                self.display_mgr.current_size = (nw, nh)
                self.bg.clear_cache()
            except Exception:
                pass
            return

        if event.type == pygame.WINDOWFOCUSLOST and self.state == self.STATE_PLAYING:
            if self.settings_mgr.get("gameplay", "auto_pause"):
                self.state = self.STATE_PAUSED
                return

        # Rebinding listens before general input
        if self.state == self.STATE_SETTINGS and self.settings_mgr.working_keybindings.listening_action is not None:
            if event.type == pygame.KEYDOWN:
                res = self.settings_mgr.working_keybindings.handle_event(event)
                if res == "conflict":
                    self._show_status(self.settings_mgr.working_keybindings.conflict_message, 4.0)
                elif res == "cancelled":
                    self._show_status("Rebind cancelled.")
                else:
                    self._show_status("Key updated (press Apply to save).")
            return

        # Conflict swap shortcut (S to swap, C/ESC to cancel)
        if self.state == self.STATE_SETTINGS and self.settings_mgr.working_keybindings.pending_conflict is not None:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    _ok, msg = self.settings_mgr.working_keybindings.confirm_swap()
                    self._show_status(msg)
                elif event.key in (pygame.K_c, pygame.K_ESCAPE):
                    self.settings_mgr.working_keybindings.cancel_listening()
                    self._show_status("Swap cancelled.")
                return

        self.input_mgr.handle_event(event)

        if event.type == pygame.MOUSEMOTION:
            menus.handle_mouse_hover(self, event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == self.STATE_MENU:
                rp = self._to_render_pos(event.pos)
                self.menu_pressed_idx = -1
                for i, r in enumerate(self._btn_rects):
                    if r.collidepoint(rp):
                        self.menu_idx = i
                        self.menu_pressed_idx = i
                        break
            menus.handle_mouse_click(self, event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.menu_pressed_idx = -1
        elif event.type == pygame.KEYDOWN:
            menus.handle_keydown(self, event.key)

    # --- Simulation & rendering entry points ---
    def update(self, dt: float) -> None:
        gameplay.update_game(self, dt)

    def render(self) -> None:
        renderer.render_frame(self)

    # --- Thin compatibility delegates for tests and helpers ---
    def _build_settings_rows(self) -> List[Tuple[str, str, str, Any]]:
        return settings_menu.build_settings_rows(self)

    def _adjust_skins_row(self, row: int, direction: int = 1) -> None:
        menus.adjust_skins_row(self, row, direction)

    def _draw_player_character(
        self,
        surf: pygame.Surface,
        x: float,
        bottom_y: float,
        state: str,
        frame_idx: int,
        sx: float,
        sy: float,
        mode: str,
        flash: bool = False,
        scale_mult: float = 1.0,
    ) -> None:
        renderer.draw_player_character(self, surf, x, bottom_y, state, frame_idx, sx, sy, mode, flash, scale_mult)

    def _draw_fox_character(
        self,
        surf: pygame.Surface,
        x: float,
        bottom_y: float,
        state: str,
        frame_idx: int,
        sx: float,
        sy: float,
        mode: str,
        scale_mult: float = 1.0,
    ) -> None:
        renderer.draw_fox_character(self, surf, x, bottom_y, state, frame_idx, sx, sy, mode, scale_mult)
