"""Game state machine and core loop orchestration (Phase 1)."""
from __future__ import annotations

import pygame

import settings
from keybinding_manager import KeybindingManager
from obstacles import ObstacleSpawner
from player import Player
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
        self.spawner = ObstacleSpawner()

        self.difficulty_key = "normal"
        self.game_speed_key = "normal"

        self.score: float = 0.0
        self.distance_px: float = 0.0
        self.elapsed: float = 0.0
        self.scroll_speed: float = settings.DIFFICULTIES[self.difficulty_key]["start_speed"]
        self.hits_taken: int = 0
        self.max_hits_phase1: int = 3
        self.high_score: int = 0
        self.scroll_offset: float = 0.0

        self.font_small = SafeFont(14)
        self.font_med = SafeFont(22)
        self.font_title = SafeFont(32)

    def start_new_run(self) -> None:
        self.player.reset()
        self.spawner.reset()
        self.score = 0.0
        self.distance_px = 0.0
        self.elapsed = 0.0
        self.hits_taken = 0
        self.scroll_offset = 0.0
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

        self.player.update(dt, self.input_mgr)
        self.spawner.update(dt, self.scroll_speed, diff["gap_multiplier"])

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
                        self.hits_taken += 1
                        if self.hits_taken >= self.max_hits_phase1:
                            self.high_score = max(self.high_score, int(self.score))
                            self.state = self.STATE_GAME_OVER
                            break

        self.input_mgr.begin_frame()

    def render(self) -> None:
        surf = self.logical_surface
        surf.fill(settings.COLOR_SKY_DEFAULT)

        # Ground track and three lane dividers
        pygame.draw.rect(
            surf,
            settings.COLOR_GROUND_DEFAULT,
            (0, settings.PATH_TOP_Y, settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT - settings.PATH_TOP_Y),
        )
        for lane_y in settings.LANE_Y:
            pygame.draw.line(surf, settings.COLOR_LANE_LINE, (0, lane_y), (settings.INTERNAL_WIDTH, lane_y), 1)
            dash_x = -int(self.scroll_offset)
            while dash_x < settings.INTERNAL_WIDTH:
                pygame.draw.line(surf, (94, 148, 72), (dash_x, lane_y + 1), (dash_x + 12, lane_y + 1), 1)
                dash_x += 32

        # Draw obstacles and player sorted by lane Y
        draw_items = []
        for obs in self.spawner.obstacles:
            draw_items.append((settings.LANE_Y[obs.lane], "obs", obs))
        draw_items.append((self.player.ground_y + 0.1, "player", self.player))
        draw_items.sort(key=lambda item: item[0])

        for _, kind, obj in draw_items:
            if kind == "obs":
                rect = obj.get_hitbox()
                color = (160, 70, 50) if obj.elevated else obj.color
                pygame.draw.rect(surf, color, rect)
                pygame.draw.rect(surf, settings.COLOR_BLACK, rect, 1)
            else:
                pygame.draw.ellipse(surf, (24, 34, 24), obj.get_shadow_rect())
                hb = obj.get_hitbox()
                visual_h = int(settings.PLAYER_HEIGHT * (0.5 if obj.is_sliding else 1.0))
                visual_rect = pygame.Rect(
                    int(obj.x - settings.PLAYER_WIDTH / 2),
                    int(obj.draw_y - visual_h),
                    settings.PLAYER_WIDTH,
                    visual_h,
                )
                color = settings.COLOR_WHITE if int(obj.hit_flash * 16) % 2 == 1 else settings.COLOR_DORA_DEFAULT
                pygame.draw.rect(surf, color, visual_rect)
                pygame.draw.rect(surf, settings.COLOR_BLACK, visual_rect, 1)
                # Subtle inner hitbox debug tint only during early test? No, keep crisp.
                _ = hb

        # HUD
        dist_m = int(self.distance_px / settings.PIXELS_PER_METER)
        hud_text = f"Score: {int(self.score)}  Dist: {dist_m}m  Hits: {self.hits_taken}/{self.max_hits_phase1}"
        surf.blit(self.font_small.render(hud_text, True, settings.COLOR_WHITE), (6, 4))

        if self.state == self.STATE_MENU:
            overlay = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT), pygame.SRCALPHA)
            overlay.fill((12, 16, 26, 170))
            surf.blit(overlay, (0, 0))
            title = self.font_med.render("Dora's Adventure", True, settings.COLOR_UI_ACCENT)
            sub = self.font_small.render("Press ENTER to Start", True, settings.COLOR_WHITE)
            hint = self.font_small.render(self.input_mgr.get_inline_hint(), True, (210, 214, 224))
            surf.blit(title, title.get_rect(center=(settings.INTERNAL_WIDTH // 2, 68)))
            surf.blit(sub, sub.get_rect(center=(settings.INTERNAL_WIDTH // 2, 100)))
            surf.blit(hint, hint.get_rect(center=(settings.INTERNAL_WIDTH // 2, 124)))
        elif self.state == self.STATE_PAUSED:
            overlay = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT), pygame.SRCALPHA)
            overlay.fill((12, 16, 26, 160))
            surf.blit(overlay, (0, 0))
            txt = self.font_med.render("PAUSED", True, settings.COLOR_WHITE)
            sub = self.font_small.render("ESC/ENTER: Resume  R: Restart", True, settings.COLOR_UI_ACCENT)
            surf.blit(txt, txt.get_rect(center=(settings.INTERNAL_WIDTH // 2, 78)))
            surf.blit(sub, sub.get_rect(center=(settings.INTERNAL_WIDTH // 2, 104)))
        elif self.state == self.STATE_GAME_OVER:
            overlay = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT), pygame.SRCALPHA)
            overlay.fill((40, 10, 16, 185))
            surf.blit(overlay, (0, 0))
            txt = self.font_med.render("GAME OVER", True, settings.COLOR_DANGER_HIGH)
            stats = self.font_small.render(
                f"Score: {int(self.score)}  Best: {self.high_score}  Dist: {dist_m}m",
                True,
                settings.COLOR_WHITE,
            )
            sub = self.font_small.render("ENTER/R: Restart  ESC: Menu", True, settings.COLOR_UI_ACCENT)
            surf.blit(txt, txt.get_rect(center=(settings.INTERNAL_WIDTH // 2, 66)))
            surf.blit(stats, stats.get_rect(center=(settings.INTERNAL_WIDTH // 2, 96)))
            surf.blit(sub, sub.get_rect(center=(settings.INTERNAL_WIDTH // 2, 120)))

        # Scale logical surface to window
        scaled = pygame.transform.scale(surf, self.screen.get_size())
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()
