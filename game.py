"""Game state machine and core loop orchestration (Phase 1)."""
from __future__ import annotations

import pygame

import settings
from background import BackgroundRenderer
from fox import Fox
from graphics_manager import GraphicsManager
from keybinding_manager import KeybindingManager
from obstacles import ObstacleSpawner
from particles import ParticlePool
from player import Player
from sprites import procedural
from sprites.loader import SpriteLoader
from stages import get_stage
from ui import SafeFont


class Game:
    """Central game controller managing states, simulation, and rendering."""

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

        self.logical_surface = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT))
        self.input_mgr = KeybindingManager()
        self.player = Player()
        self.fox = Fox()
        self.spawner = ObstacleSpawner()
        self.sprites = SpriteLoader()
        self.gfx = GraphicsManager("retro8")
        self.bg = BackgroundRenderer(self.sprites)
        self.particles = ParticlePool()
        self.stage_index: int = 0

        self.difficulty_key = "normal"
        self.game_speed_key = "normal"

        self.score: float = 0.0
        self.distance_px: float = 0.0
        self.elapsed: float = 0.0
        self.scroll_speed: float = settings.DIFFICULTIES[self.difficulty_key]["start_speed"]
        self.high_score: int = 0
        self.scroll_offset: float = 0.0
        self.catch_flash: float = 0.0

        self.font_small = SafeFont(14)
        self.font_med = SafeFont(22)
        self.font_title = SafeFont(32)

    def start_new_run(self) -> None:
        self.player.reset()
        self.fox.reset()
        self.spawner.reset()
        self.score = 0.0
        self.distance_px = 0.0
        self.elapsed = 0.0
        self.scroll_offset = 0.0
        self.catch_flash = 0.0
        diff = settings.DIFFICULTIES[self.difficulty_key]
        self.scroll_speed = diff["start_speed"]
        self.state = self.STATE_PLAYING

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return

        self.input_mgr.handle_event(event)

        if event.type != pygame.KEYDOWN:
            return

        if self.state == self.STATE_MENU:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_new_run()
            elif event.key == pygame.K_ESCAPE:
                self.running = False
        elif self.state == self.STATE_PLAYING:
            if self.input_mgr.is_just_pressed("pause"):
                self.state = self.STATE_PAUSED
            elif self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
        elif self.state == self.STATE_PAUSED:
            if self.input_mgr.is_just_pressed("pause") or event.key == pygame.K_RETURN:
                self.state = self.STATE_PLAYING
            elif self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
        elif self.state == self.STATE_GAME_OVER:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE) or self.input_mgr.is_just_pressed("restart"):
                self.start_new_run()
            elif event.key == pygame.K_ESCAPE:
                self.state = self.STATE_MENU

    def update(self, dt: float) -> None:
        dt = max(0.0, min(dt, 0.05))
        if self.state != self.STATE_PLAYING:
            self.input_mgr.begin_frame()
            return

        diff = settings.DIFFICULTIES[self.difficulty_key]
        speed_mult = settings.GAME_SPEEDS[self.game_speed_key]

        if self.fox.catching:
            self.catch_flash = max(0.0, self.catch_flash - dt * 1.4)
            self.fox.update(
                dt,
                self.elapsed,
                self.scroll_speed,
                diff["fox_speed_mult"],
                diff["fox_catchup_mult"],
                speed_mult,
            )
            if self.fox.catch_complete:
                self.high_score = max(self.high_score, int(self.score))
                self.state = self.STATE_GAME_OVER
            self.input_mgr.begin_frame()
            return

        self.elapsed += dt
        base_speed = min(
            settings.MAX_SCROLL_SPEED,
            diff["start_speed"] + self.elapsed * settings.SPEED_RAMP_PER_SEC,
        )
        self.scroll_speed = base_speed * speed_mult
        dx = self.scroll_speed * dt
        self.distance_px += dx
        self.scroll_offset = (self.scroll_offset + dx) % 32.0
        self.score += dx * 0.1

        self.bg.update(dt, self.scroll_speed)
        stage = get_stage(self.stage_index)
        self.particles.update(
            dt,
            stage.particle_type,
            self.scroll_speed,
            enabled=self.gfx.particles_enabled,
            low_end=self.low_end,
        )
        self.player.update(dt, self.input_mgr)
        self.spawner.update(dt, self.scroll_speed, diff["gap_multiplier"], stage)
        self.fox.update(
            dt,
            self.elapsed,
            self.scroll_speed,
            diff["fox_speed_mult"],
            diff["fox_catchup_mult"],
            speed_mult,
        )

        # Collision check
        player_box = self.player.get_hitbox()
        for obs in self.spawner.obstacles:
            if obs.hit:
                continue
            if abs(obs.lane - self.player.target_lane) == 0 and self.player.lane_lerp_t > 0.35:
                if player_box.colliderect(obs.get_hitbox()):
                    if not self.player.is_invulnerable:
                        obs.hit = True
                        self.player.trigger_hit()
                        self.fox.on_player_hit(shielded=False)
                        if self.fox.catching:
                            self.catch_flash = 1.0
                            break

        self.input_mgr.begin_frame()

    def render(self) -> None:
        surf = self.gfx.get_render_surface(self.screen.get_size())
        sx, sy = self.gfx.get_scales(surf.get_size())
        stage = get_stage(self.stage_index)
        self.bg.draw(surf, stage, mode=self.gfx.mode, low_end=self.low_end)

        # Draw obstacles, fox, and player sorted by lane Y
        draw_items = []
        for obs in self.spawner.obstacles:
            draw_items.append((settings.LANE_Y[obs.lane], "obs", obs))
        draw_items.append((self.player.ground_y - 0.05, "fox", self.fox))
        draw_items.append((self.player.ground_y + 0.1, "player", self.player))
        draw_items.sort(key=lambda item: item[0])

        for _, kind, obj in draw_items:
            if kind == "obs":
                rect = obj.get_hitbox()
                srect = pygame.Rect(int(rect.x * sx), int(rect.y * sy), max(2, int(rect.w * sx)), max(2, int(rect.h * sy)))
                if self.gfx.mode == "modern":
                    pygame.draw.rect(surf, obj.color, srect, border_radius=max(2, int(3 * sy)))
                    pygame.draw.rect(surf, settings.COLOR_BLACK, srect, max(1, int(sx * 0.6)), border_radius=max(2, int(3 * sy)))
                else:
                    spr = self.sprites.get_obstacle_sprite(obj.kind, scale=1)
                    if spr is not None:
                        scaled_spr = pygame.transform.scale(spr, srect.size)
                        surf.blit(scaled_spr, srect.topleft)
                    else:
                        procedural.draw_missing_placeholder(surf, srect, obj.color)
            elif kind == "fox":
                fx = obj.get_screen_x(self.player.x)
                fy = self.player.ground_y - obj.get_hop_offset()
                pygame.draw.ellipse(surf, (24, 34, 24), (int((fx - 9) * sx), int((self.player.ground_y - 2) * sy), int(18 * sx), max(2, int(4 * sy))))
                if self.gfx.mode == "modern":
                    procedural.draw_modern_fox(surf, fx * sx, fy * sy, obj.state, obj.get_frame_index(), (sx + sy) * 0.5)
                else:
                    f_spr = self.sprites.get_fox_frame(obj.state, obj.get_frame_index(), scale=1)
                    f_scaled = pygame.transform.scale(f_spr, (int(f_spr.get_width() * sx), int(f_spr.get_height() * sy)))
                    surf.blit(f_scaled, (int(fx * sx - f_scaled.get_width() / 2), int(fy * sy - f_scaled.get_height())))
            else:
                sh = obj.get_shadow_rect()
                pygame.draw.ellipse(surf, (24, 34, 24), (int(sh.x * sx), int(sh.y * sy), max(4, int(sh.w * sx)), max(2, int(sh.h * sy))))
                if self.gfx.mode == "modern":
                    procedural.draw_modern_dora(surf, obj.x * sx, obj.draw_y * sy, obj.state, obj.get_frame_index(), (sx + sy) * 0.5, int(obj.hit_flash * 16) % 2 == 1)
                else:
                    d_spr = self.sprites.get_dora_frame(obj.state, obj.get_frame_index(), scale=1)
                    if int(obj.hit_flash * 16) % 2 == 1:
                        d_spr = d_spr.copy()
                        d_spr.fill((255, 255, 255, 160), special_flags=pygame.BLEND_RGB_ADD)
                    d_scaled = pygame.transform.scale(d_spr, (int(d_spr.get_width() * sx), int(d_spr.get_height() * sy)))
                    surf.blit(d_scaled, (int(obj.x * sx - d_scaled.get_width() / 2), int(obj.draw_y * sy - d_scaled.get_height())))

        self.particles.draw(surf, sx, sy, self.gfx.mode, self.font_small)

        if self.catch_flash > 0.0:
            flash = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            flash.fill((255, 230, 210, int(190 * self.catch_flash)))
            surf.blit(flash, (0, 0))

        # HUD
        dist_m = int(self.distance_px / settings.PIXELS_PER_METER)
        hud_text = f"Score: {int(self.score)}  Dist: {dist_m}m  Fox: {int(self.fox.danger)}%"
        surf.blit(self.font_small.render(hud_text, self.gfx.mode == "modern", settings.COLOR_WHITE), (int(6 * sx), int(4 * sy)))

        rw, rh = surf.get_size()
        if self.state == self.STATE_MENU:
            overlay = pygame.Surface((rw, rh), pygame.SRCALPHA)
            overlay.fill((12, 16, 26, 150))
            surf.blit(overlay, (0, 0))
            title = self.font_med.render("Dora's Adventure", self.gfx.mode == "modern", settings.COLOR_UI_ACCENT)
            sub = self.font_small.render("Press ENTER to Start", self.gfx.mode == "modern", settings.COLOR_WHITE)
            hint = self.font_small.render(self.input_mgr.get_inline_hint(), self.gfx.mode == "modern", (210, 214, 224))
            surf.blit(title, title.get_rect(center=(rw // 2, int(68 * sy))))
            surf.blit(sub, sub.get_rect(center=(rw // 2, int(100 * sy))))
            surf.blit(hint, hint.get_rect(center=(rw // 2, int(124 * sy))))
        elif self.state == self.STATE_PAUSED:
            overlay = pygame.Surface((rw, rh), pygame.SRCALPHA)
            overlay.fill((12, 16, 26, 160))
            surf.blit(overlay, (0, 0))
            txt = self.font_med.render("PAUSED", self.gfx.mode == "modern", settings.COLOR_WHITE)
            sub = self.font_small.render("ESC/ENTER: Resume  R: Restart", self.gfx.mode == "modern", settings.COLOR_UI_ACCENT)
            surf.blit(txt, txt.get_rect(center=(rw // 2, int(78 * sy))))
            surf.blit(sub, sub.get_rect(center=(rw // 2, int(104 * sy))))
        elif self.state == self.STATE_GAME_OVER:
            overlay = pygame.Surface((rw, rh), pygame.SRCALPHA)
            overlay.fill((40, 10, 16, 185))
            surf.blit(overlay, (0, 0))
            txt = self.font_med.render("GAME OVER", self.gfx.mode == "modern", settings.COLOR_DANGER_HIGH)
            stats = self.font_small.render(
                f"Score: {int(self.score)}  Best: {self.high_score}  Dist: {dist_m}m",
                self.gfx.mode == "modern",
                settings.COLOR_WHITE,
            )
            sub = self.font_small.render("ENTER/R: Restart  ESC: Menu", self.gfx.mode == "modern", settings.COLOR_UI_ACCENT)
            surf.blit(txt, txt.get_rect(center=(rw // 2, int(66 * sy))))
            surf.blit(stats, stats.get_rect(center=(rw // 2, int(96 * sy))))
            surf.blit(sub, sub.get_rect(center=(rw // 2, int(120 * sy))))

        self.gfx.present(surf, self.screen, dt=1.0 / settings.TARGET_FPS)
        pygame.display.flip()
