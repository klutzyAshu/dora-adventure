"""Game state machine and core loop orchestration for Dora's Adventure."""
from __future__ import annotations

import random
from typing import Any, List, Tuple

import pygame

import settings
from audio import AudioManager
from background import BackgroundRenderer
from collectibles import CollectibleManager
from display_manager import DisplayManager
from fox import Fox
from graphics_manager import GraphicsManager
from keybinding_manager import ACTION_LABELS, ACTIONS
from obstacles import ObstacleSpawner
from particles import ParticlePool
from player import Player
from powerups import PowerUpManager
from save_system import SaveSystem
from settings_manager import SettingsManager
from sprites import procedural
from sprites.loader import SpriteLoader
from stages import STAGES, get_stage, stage_for_distance
import ui

SETTINGS_TABS = ("Graphics", "Controls", "Audio", "Gameplay", "Display", "Access")


class Game:
    """Central game controller coordinating state, input, simulation, and UI."""

    STATE_MENU = "MENU"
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
        self.stage_index = 0
        self.loop_count = 0
        self.stage_diff_mult = 1.0
        self.score = 0.0
        self.distance_px = 0.0
        self.elapsed = 0.0
        self.scroll_speed = 120.0
        self.coins_this_run = 0
        self.high_score = self.save_sys.high_score
        self.new_record = False
        self.catch_flash = 0.0
        self.shake_timer = 0.0
        self.stage_intro_timer = 0.0
        self.stage_intro_duration = 2.5
        self.game_over_timer = 0.0
        self.fps = 60.0
        self.status_banner = ""
        self.status_banner_timer = 0.0

        # Menu navigation state
        self.menu_idx = 0
        self.stage_sel_idx = 0
        self.pause_idx = 0
        self.gameover_idx = 0
        self.settings_tab = 0
        self.settings_row = 0
        self._btn_rects: List[pygame.Rect] = []
        self._tab_rects: List[pygame.Rect] = []
        self._row_rects: List[pygame.Rect] = []
        self._footer_rects: List[pygame.Rect] = []

        self.audio.play_music(get_stage(0).music_id)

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
        if fade:
            self.fader.trigger(self.settings_mgr.get("accessibility", "reduced_motion"))
        self.audio.play_sfx("ui_click", "ui")

    def start_new_run(self, start_stage_index: int = 0) -> None:
        self.player.reset()
        self.fox.reset()
        self.spawner.reset()
        self.collectibles.reset()
        self.powerups.reset()
        self.particles.reset()
        self.bg.reset()
        self.input_mgr.clear_state()
        stage = get_stage(start_stage_index)
        self.stage_index = stage.index
        self.loop_count = 0
        self.stage_diff_mult = stage.difficulty_mult
        self.score = 0.0
        self.distance_px = float(stage.unlock_m) * settings.PIXELS_PER_METER
        self.elapsed = 0.0
        self.catch_flash = 0.0
        self.shake_timer = 0.0
        self.coins_this_run = 0
        self.new_record = False
        self.game_over_timer = 0.0
        diff = settings.DIFFICULTIES[self.settings_mgr.get("gameplay", "difficulty")]
        self.scroll_speed = diff["start_speed"] * (1.0 + self.stage_index * settings.STAGE_SPEED_BONUS)
        self.audio.play_music(stage.music_id)
        self._begin_stage_intro()

    def _begin_stage_intro(self) -> None:
        self.stage_intro_timer = self.stage_intro_duration
        self.state = self.STATE_STAGE_INTRO
        self.audio.play_sfx("stage_transition", "sfx")

    def force_distance(self, distance_m: float) -> None:
        """Test/debug hook to jump directly to any distance and trigger stage progression."""
        self.distance_px = max(0.0, distance_m * settings.PIXELS_PER_METER)
        self._check_stage_progression()

    def _check_stage_progression(self) -> None:
        dist_m = self.distance_px / settings.PIXELS_PER_METER
        new_idx, new_loop, new_mult = stage_for_distance(dist_m)
        self.stage_diff_mult = new_mult
        if new_idx != self.stage_index or new_loop != self.loop_count:
            prev_stage = get_stage(self.stage_index)
            self.stage_index = new_idx
            self.loop_count = new_loop
            self.bg.trigger_crossfade(prev_stage)
            self.save_sys.unlock_stage(new_idx)
            self.audio.play_music(get_stage(new_idx).music_id)
            self._begin_stage_intro()

    # --- Settings schema builder (live working copy) ---
    def _build_settings_rows(self) -> List[Tuple[str, str, str, Any]]:
        """Return (label, display_value, kind, key_info) for active tab."""
        w = self.settings_mgr.working
        tab = SETTINGS_TABS[self.settings_tab]
        if tab == "Graphics":
            g = w["graphics"]
            return [
                ("Mode", settings.GRAPHICS_MODES[g["mode"]]["label"], "cycle", ("graphics", "mode", ["retro8", "classic16", "modern"])),
                ("CRT Scanlines", "ON" if g["crt"] else "OFF", "bool", ("graphics", "crt")),
                ("Scanline Int.", f"{g['scanline_intensity']}%", "slider", ("graphics", "scanline_intensity", 0, 100, 5)),
                ("CRT Flicker", "ON" if g["flicker"] else "OFF", "bool", ("graphics", "flicker")),
                ("Pixel Perfect", "ON" if g["pixel_perfect"] else "OFF", "bool", ("graphics", "pixel_perfect")),
                ("Particles", "ON" if g["particles"] else "OFF", "bool", ("graphics", "particles")),
                ("Screen Shake", "ON" if g["screen_shake"] else "OFF", "bool", ("graphics", "screen_shake")),
            ]
        if tab == "Controls":
            kb = self.settings_mgr.working_keybindings
            rows: List[Tuple[str, str, str, Any]] = [
                ("Layout", kb.layout.upper(), "kb_layout", None),
            ]
            for action in ACTIONS:
                val = "Press key..." if kb.listening_action == action else kb.get_key_name(action)
                rows.append((ACTION_LABELS[action], val, "kb_bind", action))
            rows.append(("Restore Defaults", "RESET KEYS", "kb_reset", None))
            return rows
        if tab == "Audio":
            a = w["audio"]
            return [
                ("Status", self.audio.status_message, "info", None),
                ("Master Vol", f"{a['master']}%", "slider", ("audio", "master", 0, 100, 5)),
                ("Music Vol", f"{a['music']}%", "slider", ("audio", "music", 0, 100, 5)),
                ("SFX Vol", f"{a['sfx']}%", "slider", ("audio", "sfx", 0, 100, 5)),
                ("Mute All", "ON" if a["mute"] else "OFF", "bool", ("audio", "mute")),
                ("BG Music", "ON" if a["bg_music"] else "OFF", "bool", ("audio", "bg_music")),
                ("Env Sounds", "ON" if a["env_sounds"] else "OFF", "bool", ("audio", "env_sounds")),
                ("Fox Sounds", "ON" if a["fox_sounds"] else "OFF", "bool", ("audio", "fox_sounds")),
                ("UI Sounds", "ON" if a["ui_sounds"] else "OFF", "bool", ("audio", "ui_sounds")),
            ]
        if tab == "Gameplay":
            gp = w["gameplay"]
            return [
                ("Difficulty", gp["difficulty"].title(), "cycle", ("gameplay", "difficulty", ["easy", "normal", "hard"])),
                ("Game Speed", gp["game_speed"].title(), "cycle", ("gameplay", "game_speed", ["slow", "normal", "fast"])),
                ("Auto-Pause", "ON" if gp["auto_pause"] else "OFF", "bool", ("gameplay", "auto_pause")),
                ("Show FPS", "ON" if gp["show_fps"] else "OFF", "bool", ("gameplay", "show_fps")),
                ("Show Distance", "ON" if gp["show_distance"] else "OFF", "bool", ("gameplay", "show_distance")),
                ("Show Fox Meter", "ON" if gp["show_fox_meter"] else "OFF", "bool", ("gameplay", "show_fox_meter")),
                ("Tutorial Hints", "ON" if gp["tutorial_hints"] else "OFF", "bool", ("gameplay", "tutorial_hints")),
            ]
        if tab == "Display":
            d = w["display"]
            res_list = [list(r) for r in self.display_mgr.supported_resolutions]
            cur_res = d["resolution"]
            if cur_res not in res_list:
                res_list.insert(0, cur_res)
            return [
                ("Fullscreen", "ON" if d["fullscreen"] else "OFF", "bool", ("display", "fullscreen")),
                ("Resolution", f"{cur_res[0]}x{cur_res[1]}", "cycle", ("display", "resolution", res_list)),
                ("FPS Limit", "Unlimited" if d["fps_limit"] == 0 else str(d["fps_limit"]), "cycle", ("display", "fps_limit", [30, 60, 120, 0])),
                ("Brightness", f"{d['brightness']}%", "slider", ("display", "brightness", 50, 150, 5)),
                ("UI Scale", f"{d['ui_scale']}x", "cycle", ("display", "ui_scale", [1.0, 1.5, 2.0])),
                ("Pixel Perfect", "ON" if d["pixel_perfect"] else "OFF", "bool", ("display", "pixel_perfect")),
            ]
        acc = w["accessibility"]
        return [
            ("Reduced Motion", "ON" if acc["reduced_motion"] else "OFF", "bool", ("accessibility", "reduced_motion")),
            ("High Contrast", "ON" if acc["high_contrast"] else "OFF", "bool", ("accessibility", "high_contrast")),
            ("Larger Text", "ON" if acc["large_text"] else "OFF", "bool", ("accessibility", "large_text")),
            ("Disable Shake", "ON" if acc["disable_shake"] else "OFF", "bool", ("accessibility", "disable_shake")),
            ("Visual Sounds", "ON" if acc["visual_sound_indicators"] else "OFF", "bool", ("accessibility", "visual_sound_indicators")),
        ]

    def _adjust_setting(self, row: Tuple[str, str, str, Any], direction: int = 1) -> None:
        _label, _val, kind, info = row
        w = self.settings_mgr.working
        if kind == "bool":
            sec, key = info
            w[sec][key] = not w[sec][key]
            if sec == "audio":
                self.audio.apply_settings(w["audio"])
        elif kind == "cycle":
            sec, key, opts = info
            cur = w[sec][key]
            idx = opts.index(cur) if cur in opts else 0
            w[sec][key] = opts[(idx + direction) % len(opts)]
        elif kind == "slider":
            sec, key, lo, hi, step = info
            w[sec][key] = max(lo, min(hi, w[sec][key] + direction * step))
            if sec == "audio":
                self.audio.apply_settings(w["audio"])
        elif kind == "kb_layout":
            kb = self.settings_mgr.working_keybindings
            kb.set_layout("arrows" if kb.layout == "wasd" else "wasd")
            self._show_status(f"Layout: {kb.layout.upper()} (press Apply)")
        elif kind == "kb_bind":
            self.settings_mgr.working_keybindings.start_listening(info)
        elif kind == "kb_reset":
            self.settings_mgr.working_keybindings.restore_defaults()
            self._show_status("Keybindings reset to WASD (press Apply)")
        self.audio.play_sfx("ui_click", "ui")

    # --- Event handling ---
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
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
            self._handle_mouse_hover(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_mouse_click(event.pos)
        elif event.type == pygame.KEYDOWN:
            self._handle_keydown(event.key)

    def _to_render_pos(self, win_pos: Tuple[int, int]) -> Tuple[int, int]:
        rw, rh = self.gfx.get_render_surface(self.screen.get_size()).get_size()
        ww, wh = self.screen.get_size()
        return (int(win_pos[0] * rw / max(1, ww)), int(win_pos[1] * rh / max(1, wh)))

    def _handle_mouse_hover(self, pos: Tuple[int, int]) -> None:
        rp = self._to_render_pos(pos)
        for i, r in enumerate(self._btn_rects):
            if r.collidepoint(rp):
                if self.state == self.STATE_MENU:
                    self.menu_idx = i
                elif self.state == self.STATE_STAGE_SELECT:
                    self.stage_sel_idx = i
                elif self.state == self.STATE_PAUSED:
                    self.pause_idx = i
                elif self.state == self.STATE_GAME_OVER:
                    self.gameover_idx = i
        if self.state == self.STATE_SETTINGS:
            for i, r in enumerate(self._row_rects):
                if r.collidepoint(rp):
                    self.settings_row = i

    def _handle_mouse_click(self, pos: Tuple[int, int]) -> None:
        rp = self._to_render_pos(pos)
        if self.state == self.STATE_MENU:
            for i, r in enumerate(self._btn_rects):
                if r.collidepoint(rp):
                    self.menu_idx = i
                    self._activate_menu_item()
                    return
        elif self.state == self.STATE_STAGE_SELECT:
            for i, r in enumerate(self._btn_rects):
                if r.collidepoint(rp):
                    self.stage_sel_idx = i
                    self._activate_stage_select()
                    return
        elif self.state == self.STATE_HOW_TO:
            self._set_state(self.STATE_MENU)
        elif self.state == self.STATE_PAUSED:
            for i, r in enumerate(self._btn_rects):
                if r.collidepoint(rp):
                    self.pause_idx = i
                    self._activate_pause_item()
                    return
        elif self.state == self.STATE_GAME_OVER:
            for i, r in enumerate(self._btn_rects):
                if r.collidepoint(rp):
                    self.gameover_idx = i
                    self._activate_gameover_item()
                    return
        elif self.state == self.STATE_SETTINGS:
            for i, r in enumerate(self._tab_rects):
                if r.collidepoint(rp):
                    self.settings_tab = i
                    self.settings_row = 0
                    self.audio.play_sfx("ui_click", "ui")
                    return
            rows = self._build_settings_rows()
            for i, r in enumerate(self._row_rects):
                if r.collidepoint(rp) and i < len(rows):
                    self.settings_row = i
                    direction = -1 if rp[0] < r.centerx else 1
                    self._adjust_setting(rows[i], direction if rows[i][2] == "slider" else 1)
                    return
            for i, r in enumerate(self._footer_rects):
                if r.collidepoint(rp):
                    self._activate_settings_footer(i)
                    return

    def _handle_keydown(self, key: int) -> None:
        if self.state == self.STATE_MENU:
            if key in (pygame.K_UP, pygame.K_w):
                self.menu_idx = (self.menu_idx - 1) % 5
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_idx = (self.menu_idx + 1) % 5
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate_menu_item()
            elif key == pygame.K_ESCAPE:
                self.running = False
        elif self.state == self.STATE_STAGE_SELECT:
            count = len(self.save_sys.unlocked_stages) + 1
            if key in (pygame.K_UP, pygame.K_w):
                self.stage_sel_idx = (self.stage_sel_idx - 1) % count
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.stage_sel_idx = (self.stage_sel_idx + 1) % count
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate_stage_select()
            elif key == pygame.K_ESCAPE:
                self._set_state(self.STATE_MENU)
        elif self.state == self.STATE_HOW_TO:
            if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self._set_state(self.STATE_MENU)
        elif self.state == self.STATE_SETTINGS:
            rows = self._build_settings_rows()
            if key == pygame.K_TAB:
                self.settings_tab = (self.settings_tab + 1) % len(SETTINGS_TABS)
                self.settings_row = 0
            elif key == pygame.K_UP:
                self.settings_row = (self.settings_row - 1) % len(rows)
            elif key == pygame.K_DOWN:
                self.settings_row = (self.settings_row + 1) % len(rows)
            elif key == pygame.K_LEFT:
                self._adjust_setting(rows[self.settings_row], -1)
            elif key == pygame.K_RIGHT:
                self._adjust_setting(rows[self.settings_row], 1)
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._adjust_setting(rows[self.settings_row], 1)
            elif key == pygame.K_ESCAPE:
                self._activate_settings_footer(1)  # Cancel
        elif self.state in (self.STATE_PLAYING, self.STATE_STAGE_INTRO):
            if self.input_mgr.is_just_pressed("pause"):
                self.state = self.STATE_PAUSED
                self.pause_idx = 0
            elif self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
        elif self.state == self.STATE_PAUSED:
            if key in (pygame.K_UP, pygame.K_w):
                self.pause_idx = (self.pause_idx - 1) % 4
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.pause_idx = (self.pause_idx + 1) % 4
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate_pause_item()
            elif self.input_mgr.is_just_pressed("pause"):
                self.state = self.STATE_PLAYING
            elif self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
        elif self.state == self.STATE_GAME_OVER:
            if key in (pygame.K_UP, pygame.K_LEFT, pygame.K_w, pygame.K_a):
                self.gameover_idx = (self.gameover_idx - 1) % 2
            elif key in (pygame.K_DOWN, pygame.K_RIGHT, pygame.K_s, pygame.K_d):
                self.gameover_idx = (self.gameover_idx + 1) % 2
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self._activate_gameover_item()
            elif self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
            elif key == pygame.K_ESCAPE:
                self._set_state(self.STATE_MENU)

    def _activate_menu_item(self) -> None:
        if self.menu_idx == 0:
            self.start_new_run(0)
        elif self.menu_idx == 1:
            self.stage_sel_idx = 0
            self._set_state(self.STATE_STAGE_SELECT)
        elif self.menu_idx == 2:
            self._set_state(self.STATE_HOW_TO)
        elif self.menu_idx == 3:
            self.return_state = self.STATE_MENU
            self._set_state(self.STATE_SETTINGS)
        elif self.menu_idx == 4:
            self.running = False

    def _activate_stage_select(self) -> None:
        unlocked = self.save_sys.unlocked_stages
        if self.stage_sel_idx < len(unlocked):
            self.start_new_run(unlocked[self.stage_sel_idx])
        else:
            self._set_state(self.STATE_MENU)

    def _activate_pause_item(self) -> None:
        if self.pause_idx == 0:
            self.state = self.STATE_PLAYING
        elif self.pause_idx == 1:
            self.start_new_run(0)
        elif self.pause_idx == 2:
            self.return_state = self.STATE_PAUSED
            self._set_state(self.STATE_SETTINGS)
        else:
            self._set_state(self.STATE_MENU)

    def _activate_gameover_item(self) -> None:
        if self.gameover_idx == 0:
            self.start_new_run(0)
        else:
            self._set_state(self.STATE_MENU)

    def _activate_settings_footer(self, idx: int) -> None:
        if idx == 0:  # Apply
            self.settings_mgr.apply()
            self._apply_live_settings(resize_display=True)
            self._show_status("Settings applied!")
        elif idx == 1:  # Cancel
            self.settings_mgr.cancel()
            self.audio.apply_settings(self.settings_mgr.saved["audio"])
            self._set_state(self.return_state)
        elif idx == 2:  # Reset defaults (keeps save.json intact!)
            self.settings_mgr.reset_defaults()
            self._apply_live_settings(resize_display=True)
            self._show_status("Settings reset (progress kept).")

    # --- Simulation update ---
    def update(self, dt: float) -> None:
        dt = max(0.0, min(dt, 0.05))
        if dt > 0:
            self.fps = self.fps * 0.9 + (1.0 / dt) * 0.1
        self.fader.update(dt)
        self.audio.update(dt)
        if self.status_banner_timer > 0.0:
            self.status_banner_timer = max(0.0, self.status_banner_timer - dt)
        if self.shake_timer > 0.0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        stage = get_stage(self.stage_index)
        reduced = self.settings_mgr.get("accessibility", "reduced_motion")

        if self.state in (self.STATE_MENU, self.STATE_STAGE_SELECT, self.STATE_HOW_TO, self.STATE_SETTINGS):
            self.bg.update(dt, 28.0 if not reduced else 0.0)
            self.particles.update(dt, stage.particle_type, 28.0, self.gfx.particles_enabled, self.low_end, reduced)
            self.input_mgr.begin_frame()
            return

        if self.state == self.STATE_GAME_OVER:
            self.game_over_timer = min(1.0, self.game_over_timer + dt)
            self.input_mgr.begin_frame()
            return

        if self.state == self.STATE_STAGE_INTRO:
            self.stage_intro_timer -= dt
            self.bg.update(dt, self.scroll_speed * 0.55)
            self.particles.update(dt, stage.particle_type, self.scroll_speed * 0.55, self.gfx.particles_enabled, self.low_end, reduced)
            self.player.anim_time += dt
            self.fox.anim_time += dt
            if self.stage_intro_timer <= 0.0:
                self.state = self.STATE_PLAYING
            self.input_mgr.begin_frame()
            return

        if self.state != self.STATE_PLAYING:
            self.input_mgr.begin_frame()
            return

        diff = settings.DIFFICULTIES[self.settings_mgr.get("gameplay", "difficulty")]
        speed_mult = settings.GAME_SPEEDS[self.settings_mgr.get("gameplay", "game_speed")]

        if self.fox.catching:
            self.catch_flash = max(0.0, self.catch_flash - dt * 1.4)
            self.fox.update(dt, self.elapsed, self.scroll_speed, diff["fox_speed_mult"] * self.stage_diff_mult, diff["fox_catchup_mult"], speed_mult)
            if self.fox.catch_complete:
                dist_m = self.distance_px / settings.PIXELS_PER_METER
                self.new_record = self.save_sys.record_run(int(self.score), dist_m, self.coins_this_run)
                self.high_score = self.save_sys.high_score
                self.game_over_timer = 0.0
                self.gameover_idx = 0
                self.state = self.STATE_GAME_OVER
            self.input_mgr.begin_frame()
            return

        self.elapsed += dt
        stage_bonus = 1.0 + self.stage_index * settings.STAGE_SPEED_BONUS
        base_speed = min(settings.MAX_SCROLL_SPEED, diff["start_speed"] + self.elapsed * settings.SPEED_RAMP_PER_SEC) * stage_bonus * self.powerups.speed_multiplier
        self.scroll_speed = base_speed * speed_mult
        dx = self.scroll_speed * dt
        self.distance_px += dx
        self.score += dx * 0.1
        self._check_stage_progression()

        stage = get_stage(self.stage_index)
        self.bg.update(dt, self.scroll_speed)
        self.particles.update(dt, stage.particle_type, self.scroll_speed, self.gfx.particles_enabled, self.low_end, reduced)

        self.player.update(dt, self.input_mgr)
        if self.player.just_jumped:
            self.audio.play_sfx("jump", "sfx")
        elif self.player.just_slid:
            self.audio.play_sfx("slide", "sfx")
        elif self.player.just_landed and self.gfx.particles_enabled:
            self.particles.emit_dust(self.player.x, self.player.ground_y)

        self.spawner.update(dt, self.scroll_speed, diff["gap_multiplier"], stage)
        player_box = self.player.get_hitbox()

        # Coins
        for coin, val in self.collectibles.update(
            dt, self.scroll_speed, self.player.x, self.player.draw_y, player_box,
            self.powerups.has_magnet, self.powerups.has_double_coins,
            self.spawner.last_window_safe_lane, self.spawner.obstacles,
        ):
            self.coins_this_run += val
            self.score += val * 10
            self.fox.on_coin_collected()
            self.audio.play_sfx("coin", "sfx")
            if self.gfx.particles_enabled:
                self.particles.emit_sparkles(coin.x, coin.y)
            self.particles.emit_text(f"+{val}", coin.x, coin.y - 6)

        # Power-ups
        for kind, snd_id in self.powerups.update(dt, self.scroll_speed, player_box, self.spawner.last_window_safe_lane):
            col = settings.POWERUP_DEFS[kind]["color"]
            self.audio.play_sfx(snd_id, "sfx")
            if self.gfx.particles_enabled:
                self.particles.emit_sparkles(self.player.x, self.player.draw_y - 12, color=col, count=12)
            self.particles.emit_text(self.powerups.banner_message, self.player.x, self.player.draw_y - 26, color=col)
            if kind == "fox_repellent":
                self.fox.apply_repellent(150.0, 5.0)

        self.fox.update(dt, self.elapsed, self.scroll_speed, diff["fox_speed_mult"] * self.stage_diff_mult, diff["fox_catchup_mult"], speed_mult)
        if self.fox.just_snarled:
            self.audio.play_sfx("fox_growl", "fox")

        # Obstacle collisions
        for obs in self.spawner.obstacles:
            if obs.hit:
                continue
            if abs(obs.lane - self.player.target_lane) == 0 and self.player.lane_lerp_t > 0.35:
                if player_box.colliderect(obs.get_hitbox()) and not self.player.is_invulnerable:
                    obs.hit = True
                    self.audio.play_sfx("hit", "sfx")
                    if self.powerups.consume_shield():
                        self.player.invuln_timer = 0.6
                        self.particles.emit_text("Shield Broken!", self.player.x, self.player.draw_y - 24, (72, 224, 240))
                    else:
                        self.player.trigger_hit()
                        self.shake_timer = 0.22
                        if self.gfx.particles_enabled:
                            if obs.kind == "water_pit":
                                self.particles.emit_mud_splash(self.player.x, self.player.ground_y)
                            else:
                                self.particles.emit_dust(self.player.x, self.player.ground_y)
                        self.fox.on_player_hit(shielded=False)
                        if self.fox.catching:
                            self.catch_flash = 1.0
                            break

        self.input_mgr.begin_frame()

    # --- Rendering ---
    def render(self) -> None:
        surf = self.gfx.get_render_surface(self.screen.get_size())
        rw, rh = surf.get_size()
        sx, sy = self.gfx.get_scales((rw, rh))
        mode = self.gfx.mode
        acc = self.settings_mgr.saved["accessibility"]
        ui_scale = float(self.settings_mgr.saved["display"]["ui_scale"])
        scale_factor = (sx + sy) * 0.5
        theme = ui.get_theme(mode, high_contrast=bool(acc["high_contrast"]))
        font_sm = self.fonts.get(mode, max(8, int(9 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
        font_md = self.fonts.get(mode, max(12, int(13 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
        font_lg = self.fonts.get(mode, max(16, int(19 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
        stage = get_stage(self.stage_index)

        self.bg.draw(surf, stage, mode=mode, low_end=self.low_end, reduced_motion=bool(acc["reduced_motion"]))

        if self.state in (self.STATE_PLAYING, self.STATE_STAGE_INTRO, self.STATE_PAUSED, self.STATE_GAME_OVER):
            self._draw_world_entities(surf, sx, sy, mode, font_sm)

        if self.catch_flash > 0.0:
            flash = pygame.Surface((rw, rh), pygame.SRCALPHA)
            flash.fill((255, 230, 210, int(190 * self.catch_flash)))
            surf.blit(flash, (0, 0))

        self._btn_rects = []
        self._tab_rects = []
        self._row_rects = []
        self._footer_rects = []
        dist_m = int(self.distance_px / settings.PIXELS_PER_METER)

        if self.state in (self.STATE_PLAYING, self.STATE_STAGE_INTRO, self.STATE_PAUSED):
            gp = self.settings_mgr.saved["gameplay"]
            opts = {
                "show_fps": bool(gp["show_fps"]),
                "show_distance": bool(gp["show_distance"]),
                "show_fox_meter": bool(gp["show_fox_meter"]),
                "visual_sound_indicators": bool(acc["visual_sound_indicators"]),
            }
            ui.draw_hud(
                surf, theme, font_sm, int(self.score), dist_m, self.coins_this_run,
                self.scroll_speed, stage.name, self.fox.danger, self.powerups, self.sprites,
                mode, opts, self.fps, self.audio.last_visual_indicator,
            )

        if self.state == self.STATE_MENU:
            self._draw_menu(surf, theme, font_sm, font_lg)
        elif self.state == self.STATE_STAGE_SELECT:
            self._draw_stage_select(surf, theme, font_sm, font_md)
        elif self.state == self.STATE_HOW_TO:
            self._draw_how_to(surf, theme, font_sm, font_md)
        elif self.state == self.STATE_SETTINGS:
            self._draw_settings(surf, theme, font_sm, font_md)
        elif self.state == self.STATE_STAGE_INTRO:
            self._draw_stage_intro(surf, stage, font_md, sx, sy)
        elif self.state == self.STATE_PAUSED:
            self._draw_pause(surf, theme, font_sm, font_md)
        elif self.state == self.STATE_GAME_OVER:
            self._draw_game_over(surf, theme, font_sm, font_md, font_lg, dist_m)

        self.fader.draw(surf)
        shake = (0, 0)
        if self.shake_timer > 0.0:
            amp = max(1, int(3 * scale_factor))
            shake = (random.randint(-amp, amp), random.randint(-amp, amp))
        brightness = float(self.settings_mgr.saved["display"]["brightness"]) / 100.0
        self.gfx.present(surf, self.screen, dt=1.0 / 60.0, shake_offset=shake, brightness=brightness, reduced_motion=bool(acc["reduced_motion"]))
        pygame.display.flip()

    def _draw_world_entities(self, surf: pygame.Surface, sx: float, sy: float, mode: str, font_sm) -> None:
        items = [(settings.LANE_Y[o.lane], "obs", o) for o in self.spawner.obstacles]
        items.append((self.player.ground_y - 0.05, "fox", self.fox))
        items.append((self.player.ground_y + 0.1, "player", self.player))
        items.sort(key=lambda t: t[0])

        for _, kind, obj in items:
            if kind == "obs":
                rect = obj.get_hitbox()
                srect = pygame.Rect(int(rect.x * sx), int(rect.y * sy), max(2, int(rect.w * sx)), max(2, int(rect.h * sy)))
                if mode == "modern":
                    pygame.draw.rect(surf, obj.color, srect, border_radius=max(2, int(3 * sy)))
                    pygame.draw.rect(surf, settings.COLOR_BLACK, srect, 1, border_radius=max(2, int(3 * sy)))
                else:
                    spr = self.sprites.get_obstacle_sprite(obj.kind, 1)
                    if spr is not None:
                        surf.blit(pygame.transform.scale(spr, srect.size), srect.topleft)
                    else:
                        procedural.draw_missing_placeholder(surf, srect, obj.color)
            elif kind == "fox":
                fx = obj.get_screen_x(self.player.x)
                fy = self.player.ground_y - obj.get_hop_offset()
                pygame.draw.ellipse(surf, (24, 34, 24), (int((fx - 9) * sx), int((self.player.ground_y - 2) * sy), int(18 * sx), max(2, int(4 * sy))))
                if mode == "modern":
                    procedural.draw_modern_fox(surf, fx * sx, fy * sy, obj.state, obj.get_frame_index(), (sx + sy) * 0.5)
                else:
                    f_spr = self.sprites.get_fox_frame(obj.state, obj.get_frame_index(), 1)
                    fs = pygame.transform.scale(f_spr, (int(f_spr.get_width() * sx), int(f_spr.get_height() * sy)))
                    surf.blit(fs, (int(fx * sx - fs.get_width() / 2), int(fy * sy - fs.get_height())))
            else:
                sh = obj.get_shadow_rect()
                pygame.draw.ellipse(surf, (24, 34, 24), (int(sh.x * sx), int(sh.y * sy), max(4, int(sh.w * sx)), max(2, int(sh.h * sy))))
                flash = int(obj.hit_flash * 16) % 2 == 1
                if mode == "modern":
                    procedural.draw_modern_dora(surf, obj.x * sx, obj.draw_y * sy, obj.state, obj.get_frame_index(), (sx + sy) * 0.5, flash)
                else:
                    d_spr = self.sprites.get_dora_frame(obj.state, obj.get_frame_index(), 1)
                    if flash:
                        d_spr = d_spr.copy()
                        d_spr.fill((255, 255, 255, 160), special_flags=pygame.BLEND_RGB_ADD)
                    ds = pygame.transform.scale(d_spr, (int(d_spr.get_width() * sx), int(d_spr.get_height() * sy)))
                    surf.blit(ds, (int(obj.x * sx - ds.get_width() / 2), int(obj.draw_y * sy - ds.get_height())))

        self.collectibles.draw(surf, sx, sy, mode, self.sprites)
        self.powerups.draw(surf, sx, sy, mode, self.sprites)
        if self.powerups.has_shield:
            rad = max(10, int(14 * (sx + sy) * 0.5))
            pygame.draw.circle(surf, (72, 224, 240), (int(self.player.x * sx), int((self.player.draw_y - 11) * sy)), rad, max(1, int(sx)))
        self.particles.draw(surf, sx, sy, mode, font_sm)

    def _draw_menu(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_lg) -> None:
        rw, rh = surf.get_size()
        sx, sy = self.gfx.get_scales((rw, rh))
        veil = pygame.Surface((rw, rh), pygame.SRCALPHA)
        veil.fill((12, 16, 28, 120))
        surf.blit(veil, (0, 0))
        title = font_lg.render("DORA'S ADVENTURE", theme.antialias, theme.accent)
        sub = font_sm.render("The Endless Escape", theme.antialias, theme.text)
        surf.blit(title, title.get_rect(center=(rw // 2, int(rh * 0.16))))
        surf.blit(sub, sub.get_rect(center=(rw // 2, int(rh * 0.25))))
        # Silhouettes of Dora and fox on logo edges
        procedural.draw_modern_fox(surf, rw * 0.16, rh * 0.80, "run", int(self.bg.anim_time * 8) % 4, (sx + sy) * 0.6)
        procedural.draw_modern_dora(surf, rw * 0.84, rh * 0.80, "RUN", int(self.bg.anim_time * 10) % 6, (sx + sy) * 0.6)
        labels = ["Play", "Stage Select", "How to Play", "Settings", "Quit"]
        bw, bh, gap = int(rw * 0.36), max(16, int(rh * 0.085)), max(4, int(rh * 0.025))
        self._btn_rects = ui.draw_button_list(surf, labels, self.menu_idx, rw // 2, int(rh * 0.34), bw, bh, gap, font_sm, theme)
        # Compact bottom hint showing high score and current mode
        foot = font_sm.render(
            f"Best: {self.save_sys.high_score}   Mode: {settings.GRAPHICS_MODES[self.gfx.mode]['label']}",
            theme.antialias,
            theme.muted,
        )
        surf.blit(foot, foot.get_rect(midbottom=(rw // 2, rh - max(4, int(rh * 0.025)))))

    def _draw_stage_select(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
        rw, rh = surf.get_size()
        ui.draw_panel(surf, pygame.Rect(int(rw * 0.16), int(rh * 0.10), int(rw * 0.68), int(rh * 0.80)), theme)
        t = font_md.render("STAGE SELECT", theme.antialias, theme.accent)
        surf.blit(t, t.get_rect(center=(rw // 2, int(rh * 0.19))))
        unlocked = self.save_sys.unlocked_stages
        labels = [f"{STAGES[i].index + 1}. {STAGES[i].name} ({STAGES[i].unlock_m}m)" for i in unlocked] + ["Back"]
        bw, bh, gap = int(rw * 0.56), max(15, int(rh * 0.075)), max(4, int(rh * 0.02))
        self._btn_rects = ui.draw_button_list(surf, labels, self.stage_sel_idx, rw // 2, int(rh * 0.28), bw, bh, gap, font_sm, theme)

    def _draw_how_to(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
        rw, rh = surf.get_size()
        ui.draw_panel(surf, pygame.Rect(int(rw * 0.08), int(rh * 0.08), int(rw * 0.84), int(rh * 0.84)), theme)
        t = font_md.render("HOW TO PLAY", theme.antialias, theme.accent)
        surf.blit(t, t.get_rect(center=(rw // 2, int(rh * 0.16))))
        lines = [
            "Dora wandered into a mysterious forest.",
            "A strange fox chases her across six worlds.",
            "Dodge hazards, grab coins, survive as long as you can!",
            f"Controls: {self.input_mgr.get_inline_hint()}",
            "Fox closes in on hits, falls back on 5s clean runs.",
            "Power-ups: Speed, Shield, Magnet, Repellent, 2x Coins.",
            "Press ENTER or click to return.",
        ]
        y = int(rh * 0.25)
        for line in lines:
            l = font_sm.render(line, theme.antialias, theme.text)
            surf.blit(l, l.get_rect(center=(rw // 2, y)))
            y += max(12, int(rh * 0.088))

    def _draw_settings(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
        rw, rh = surf.get_size()
        panel = pygame.Rect(int(rw * 0.06), int(rh * 0.06), int(rw * 0.88), int(rh * 0.88))
        ui.draw_panel(surf, panel, theme)
        title = "SETTINGS" + ("  *Unsaved*" if self.settings_mgr.is_dirty() else "")
        ts = font_md.render(title, theme.antialias, theme.accent if self.settings_mgr.is_dirty() else theme.text)
        surf.blit(ts, ts.get_rect(midtop=(rw // 2, panel.top + 6)))

        # Tabs
        tw = panel.width // len(SETTINGS_TABS) - 4
        th = max(14, int(rh * 0.07))
        ty = panel.top + font_md.get_height() + 10
        for i, name in enumerate(SETTINGS_TABS):
            tr = pygame.Rect(panel.left + 8 + i * (tw + 3), ty, tw, th)
            sel = i == self.settings_tab
            pygame.draw.rect(surf, theme.btn_hover if sel else theme.btn_bg, tr, border_radius=theme.radius)
            pygame.draw.rect(surf, theme.accent if sel else theme.border, tr, 1, border_radius=theme.radius)
            lbl = font_sm.render(name, theme.antialias, theme.accent if sel else theme.text)
            surf.blit(lbl, lbl.get_rect(center=tr.center))
            self._tab_rects.append(tr)

        # Rows
        rows = self._build_settings_rows()
        ry = ty + th + 6
        rh_item = max(13, min(int(rh * 0.068), (panel.bottom - ry - 44) // max(1, len(rows))))
        for i, (label, val, _kind, _info) in enumerate(rows):
            rr = pygame.Rect(panel.left + 12, ry + i * (rh_item + 2), panel.width - 24, rh_item)
            if i == self.settings_row:
                pygame.draw.rect(surf, theme.btn_hover, rr, border_radius=theme.radius)
            l_s = font_sm.render(label, theme.antialias, theme.text)
            v_s = font_sm.render(val, theme.antialias, theme.accent if i == self.settings_row else theme.muted)
            surf.blit(l_s, (rr.left + 6, rr.centery - l_s.get_height() // 2))
            surf.blit(v_s, (rr.right - v_s.get_width() - 6, rr.centery - v_s.get_height() // 2))
            self._row_rects.append(rr)

        # Footer: Apply / Cancel(Back) / Reset
        fw = panel.width // 3 - 12
        fh = max(16, int(rh * 0.075))
        fy = panel.bottom - fh - 8
        mid_lbl = "Cancel" if self.settings_mgr.is_dirty() else "Back"
        for i, flbl in enumerate(("Apply", mid_lbl, "Reset")):
            fr = pygame.Rect(panel.left + 10 + i * (fw + 8), fy, fw, fh)
            pygame.draw.rect(surf, theme.btn_bg, fr, border_radius=theme.radius)
            pygame.draw.rect(surf, theme.accent if i == 0 else theme.border, fr, 1, border_radius=theme.radius)
            t = font_sm.render(flbl, theme.antialias, theme.text)
            surf.blit(t, t.get_rect(center=fr.center))
            self._footer_rects.append(fr)

        if self.status_banner_timer > 0.0 and self.status_banner:
            msg = font_sm.render(self.status_banner, theme.antialias, theme.accent)
            surf.blit(msg, msg.get_rect(midbottom=(rw // 2, fy - 3)))

    def _draw_stage_intro(self, surf: pygame.Surface, stage, font_md, sx: float, sy: float) -> None:
        rw, rh = surf.get_size()
        t = 1.0 - max(0.0, self.stage_intro_timer / self.stage_intro_duration)
        slide_in = min(1.0, t / 0.25)
        fade_out = 1.0 if t < 0.72 else max(0.0, 1.0 - (t - 0.72) / 0.28)
        bw, bh = int(rw * 0.68), max(28, int(42 * sy))
        bx = int(-bw + (rw / 2 + bw / 2) * (slide_in * (2.0 - slide_in)))
        by = int(rh * 0.30 - bh / 2)
        banner = pygame.Surface((bw, bh), pygame.SRCALPHA)
        banner.fill((16, 20, 32, int(215 * fade_out)))
        pygame.draw.rect(banner, (*stage.accent_color, int(255 * fade_out)), banner.get_rect(), 2)
        title = f"Stage {stage.index + 1}: {stage.name}" + (f" (Loop {self.loop_count})" if self.loop_count else "")
        ts = font_md.render(title, self.gfx.mode == "modern", stage.accent_color)
        ts.set_alpha(int(255 * fade_out))
        banner.blit(ts, ts.get_rect(center=(bw // 2, bh // 2)))
        surf.blit(banner, (bx, by))

    def _draw_pause(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
        rw, rh = surf.get_size()
        ui.draw_panel(surf, pygame.Rect(int(rw * 0.24), int(rh * 0.14), int(rw * 0.52), int(rh * 0.72)), theme)
        t = font_md.render("PAUSED", theme.antialias, theme.accent)
        surf.blit(t, t.get_rect(center=(rw // 2, int(rh * 0.24))))
        labels = ["Resume", "Restart", "Settings", "Main Menu"]
        bw, bh, gap = int(rw * 0.34), max(16, int(rh * 0.085)), max(4, int(rh * 0.025))
        self._btn_rects = ui.draw_button_list(surf, labels, self.pause_idx, rw // 2, int(rh * 0.33), bw, bh, gap, font_sm, theme)
        hint = font_sm.render(self.input_mgr.get_inline_hint(), theme.antialias, theme.muted)
        surf.blit(hint, hint.get_rect(center=(rw // 2, int(rh * 0.80))))

    def _draw_game_over(self, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md, font_lg, dist_m: int) -> None:
        rw, rh = surf.get_size()
        ui.draw_panel(surf, pygame.Rect(int(rw * 0.18), int(rh * 0.12), int(rw * 0.64), int(rh * 0.76)), theme)
        t = font_lg.render("GAME OVER", theme.antialias, settings.COLOR_DANGER_HIGH)
        surf.blit(t, t.get_rect(center=(rw // 2, int(rh * 0.22))))
        if self.new_record:
            nr = font_md.render("NEW RECORD!", theme.antialias, theme.accent)
            surf.blit(nr, nr.get_rect(center=(rw // 2, int(rh * 0.32))))
        k = self.game_over_timer
        stats = [
            f"Score: {int(self.score * k)}   Best: {self.high_score}",
            f"Distance: {int(dist_m * k)}m   Coins: {int(self.coins_this_run * k)}",
        ]
        y = int(rh * 0.43)
        for line in stats:
            s = font_sm.render(line, theme.antialias, theme.text)
            surf.blit(s, s.get_rect(center=(rw // 2, y)))
            y += max(14, int(rh * 0.09))
        bw, bh, gap = int(rw * 0.34), max(16, int(rh * 0.09)), max(6, int(rh * 0.03))
        self._btn_rects = ui.draw_button_list(surf, ["Restart", "Main Menu"], self.gameover_idx, rw // 2, int(rh * 0.62), bw, bh, gap, font_sm, theme)
