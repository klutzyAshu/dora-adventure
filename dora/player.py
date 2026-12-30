"""Dora player controller: states, lanes, jump/slide physics, and hitbox."""
from __future__ import annotations

import pygame

from dora import settings


class Player:
    """Dora with smooth lane changes, jump/slide physics, and state machine."""

    STATE_RUN = "RUN"
    STATE_JUMP = "JUMP"
    STATE_SLIDE = "SLIDE"
    STATE_FALL = "FALL"
    STATE_HIT = "HIT"
    STATE_LAND = "LAND"

    def __init__(self) -> None:
        self.x: float = settings.PLAYER_SCREEN_X
        self.lane: int = 1
        self.from_lane: int = 1
        self.target_lane: int = 1
        self.lane_lerp_t: float = 1.0
        self.y_base: float = float(settings.LANE_Y[self.lane])
        self.z_height: float = 0.0  # Height above ground (>= 0)

        self.state: str = self.STATE_RUN
        self.state_timer: float = 0.0
        self.anim_time: float = 0.0
        self.jump_timer: float = 0.0
        self.slide_timer: float = 0.0
        self.hit_timer: float = 0.0
        self.land_timer: float = 0.0
        self.invuln_timer: float = 0.0
        self.hit_flash: float = 0.0
        self.just_jumped: bool = False
        self.just_slid: bool = False
        self.just_landed: bool = False
        self.just_switched_lane: bool = False

    def reset(self) -> None:
        self.__init__()

    @property
    def is_grounded(self) -> bool:
        return self.z_height <= 0.001

    @property
    def is_sliding(self) -> bool:
        return self.state == self.STATE_SLIDE

    @property
    def is_invulnerable(self) -> bool:
        return self.invuln_timer > 0.0

    @property
    def ground_y(self) -> float:
        return self.y_base

    @property
    def draw_y(self) -> float:
        return self.y_base - self.z_height

    def get_hitbox(self) -> pygame.Rect:
        """Forgiving collision box (~70% of sprite, halved height while sliding)."""
        scale = settings.PLAYER_HITBOX_SCALE
        hb_w = max(6, int(settings.PLAYER_WIDTH * scale))
        base_h = settings.PLAYER_HEIGHT * scale
        if self.is_sliding:
            base_h *= settings.SLIDE_HEIGHT_SCALE
        hb_h = max(6, int(base_h))
        left = int(self.x - hb_w / 2)
        bottom = int(self.draw_y)
        return pygame.Rect(left, bottom - hb_h, hb_w, hb_h)

    def get_shadow_rect(self) -> pygame.Rect:
        w = max(6, int(14 - (self.z_height / settings.JUMP_PEAK_HEIGHT) * 6))
        return pygame.Rect(int(self.x - w / 2), int(self.y_base - 2), w, 4)

    def trigger_hit(self) -> None:
        self.state = self.STATE_HIT
        self.hit_timer = settings.HIT_STUN_TIME
        self.invuln_timer = settings.INVULN_AFTER_HIT
        self.hit_flash = 0.55
        self.slide_timer = 0.0

    def update(self, dt: float, input_mgr) -> None:
        """Advance state machine using action queries from keybinding_manager."""
        self.just_jumped = False
        self.just_slid = False
        self.just_landed = False
        self.just_switched_lane = False
        self.anim_time += dt

        if self.invuln_timer > 0.0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.hit_flash > 0.0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        # Lane switching (allowed while running, jumping, sliding, falling)
        if input_mgr.is_just_pressed("left"):
            self._change_lane(-1)
        elif input_mgr.is_just_pressed("right"):
            self._change_lane(1)

        # Smooth 0.12s interpolation between lanes
        if self.lane_lerp_t < 1.0:
            self.lane_lerp_t = min(1.0, self.lane_lerp_t + dt / settings.LANE_SWITCH_TIME)
            ease = self.lane_lerp_t * (2.0 - self.lane_lerp_t)  # ease-out quad
            y0 = settings.LANE_Y[self.from_lane]
            y1 = settings.LANE_Y[self.target_lane]
            self.y_base = y0 + (y1 - y0) * ease
            if self.lane_lerp_t >= 1.0:
                self.lane = self.target_lane

        # Jump / slide inputs (only from ground)
        if self.is_grounded:
            if input_mgr.is_just_pressed("jump") and self.state not in (self.STATE_JUMP, self.STATE_FALL):
                self._start_jump()
            elif input_mgr.is_just_pressed("slide") and self.state not in (self.STATE_SLIDE,):
                self._start_slide()

        # State timers and vertical motion
        if self.state == self.STATE_HIT:
            self.hit_timer -= dt
            if self.z_height > 0.0:
                self.jump_timer += dt
                self._update_jump_arc()
            if self.hit_timer <= 0.0:
                if self.z_height > 0.0:
                    self.state = self.STATE_FALL
                else:
                    self.state = self.STATE_RUN

        elif self.state in (self.STATE_JUMP, self.STATE_FALL):
            self.jump_timer += dt
            self._update_jump_arc()
            if self.jump_timer >= settings.JUMP_AIRTIME * 0.5 and self.state == self.STATE_JUMP:
                self.state = self.STATE_FALL
            if self.jump_timer >= settings.JUMP_AIRTIME:
                self.jump_timer = 0.0
                self.z_height = 0.0
                self.state = self.STATE_LAND
                self.land_timer = settings.LAND_TIME
                self.just_landed = True

        elif self.state == self.STATE_SLIDE:
            self.slide_timer -= dt
            if self.slide_timer <= 0.0:
                self.slide_timer = 0.0
                self.state = self.STATE_RUN

        elif self.state == self.STATE_LAND:
            self.land_timer -= dt
            if self.land_timer <= 0.0:
                self.land_timer = 0.0
                self.state = self.STATE_RUN

        else:
            self.state = self.STATE_RUN

        self.state_timer += dt

    def _change_lane(self, delta: int) -> None:
        new_lane = max(0, min(settings.NUM_LANES - 1, self.target_lane + delta))
        if new_lane == self.target_lane:
            return
        self.from_lane = self.target_lane
        self.target_lane = new_lane
        self.lane = new_lane
        self.lane_lerp_t = 0.0
        self.just_switched_lane = True

    def _start_jump(self) -> None:
        self.state = self.STATE_JUMP
        self.jump_timer = 0.0
        self.slide_timer = 0.0
        self.land_timer = 0.0
        self.just_jumped = True

    def _start_slide(self) -> None:
        self.state = self.STATE_SLIDE
        self.slide_timer = settings.SLIDE_DURATION
        self.land_timer = 0.0
        self.just_slid = True

    def _update_jump_arc(self) -> None:
        t = max(0.0, min(1.0, self.jump_timer / settings.JUMP_AIRTIME))
        # Smooth parabola peaking at JUMP_PEAK_HEIGHT at t = 0.5
        self.z_height = 4.0 * settings.JUMP_PEAK_HEIGHT * t * (1.0 - t)

    def get_frame_index(self) -> int:
        """Return animation frame index matching Section 6 frame counts."""
        if self.state == self.STATE_RUN:
            return int(self.anim_time * 12.0) % 6
        if self.state == self.STATE_JUMP:
            return 0 if self.jump_timer < settings.JUMP_AIRTIME * 0.2 else 1
        if self.state == self.STATE_SLIDE:
            return 0
        if self.state == self.STATE_FALL:
            return 0
        if self.state == self.STATE_HIT:
            return int(self.anim_time * 14.0) % 2
        if self.state == self.STATE_LAND:
            return 0 if self.land_timer > settings.LAND_TIME * 0.5 else 1
        return 0
