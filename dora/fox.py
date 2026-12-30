"""Fox pursuer logic: gap, danger meter, chase speed, reactions, and catch sequence."""
from __future__ import annotations

from dora import settings


class Fox:
    """Chases Dora from the left side; triggers catch sequence when gap hits 0."""

    STATE_RUN = "run"
    STATE_SNARL = "snarl"
    STATE_LUNGE = "lunge"
    STATE_HOP = "hop"

    def __init__(self, start_gap: float = settings.FOX_START_GAP) -> None:
        self.max_gap: float = settings.FOX_MAX_GAP
        self.gap: float = max(0.0, min(self.max_gap, start_gap))
        self.clean_run_timer: float = 0.0
        self.repellent_timer: float = 0.0
        self.hop_timer: float = 0.0
        self.bounce_offset: float = 0.0
        self.anim_time: float = 0.0
        self.state: str = self.STATE_RUN
        self.catching: bool = False
        self.catch_timer: float = 0.0
        self.catch_complete: bool = False
        self.base_chase_speed: float = 1.6  # Constant baseline closing rate before 1 km
        self.last_chase_speed: float = 0.0
        self.snarl_triggered: bool = False
        self.just_snarled: bool = False
        self.just_lunged: bool = False

    def reset(self, start_gap: float = settings.FOX_START_GAP) -> None:
        self.__init__(start_gap=start_gap)

    @property
    def danger(self) -> float:
        """0 (safe) to 100 (caught)."""
        return max(0.0, min(100.0, 100.0 - (self.gap / self.max_gap) * 100.0))

    @property
    def is_snarling(self) -> bool:
        return self.gap < settings.FOX_SNARL_GAP

    def get_screen_x(self, player_x: float = settings.PLAYER_SCREEN_X) -> float:
        """Map logical gap (0..400) to fox screen X behind Dora."""
        if self.catching:
            t = min(1.0, self.catch_timer / 0.35)
            return player_x - 22.0 + 18.0 * t
        ratio = self.gap / self.max_gap
        # At gap=0 fox sits right behind Dora (player_x - 14); at max_gap near left edge
        x = (player_x - 14.0) - ratio * (player_x - 8.0) - self.bounce_offset
        return max(-14.0, min(player_x - 8.0, x))

    def on_player_hit(self, shielded: bool = False) -> bool:
        """Shrink gap on obstacle hit unless shielded or repelled. Returns True if gap shrank."""
        if shielded or self.repellent_timer > 0.0 or self.catching:
            return False
        self.gap = max(0.0, self.gap - settings.FOX_HIT_PENALTY)
        self.clean_run_timer = 0.0
        if self.gap <= 0.0:
            self.start_catch()
        return True

    def on_coin_collected(self) -> None:
        """Play a small reactive hop when Dora grabs a coin."""
        if not self.catching:
            self.hop_timer = 0.28

    def apply_repellent(self, push_back: float = 150.0, duration: float = 5.0) -> None:
        """Push fox back and block gap shrinking for `duration` seconds."""
        self.gap = min(self.max_gap, self.gap + push_back)
        self.repellent_timer = max(self.repellent_timer, duration)
        self.bounce_offset = 10.0

    def start_catch(self) -> None:
        if self.catching:
            return
        self.gap = 0.0
        self.catching = True
        self.catch_timer = 0.0
        self.catch_complete = False
        self.state = self.STATE_LUNGE
        self.just_lunged = True

    def update(
        self,
        dt: float,
        elapsed: float,
        scroll_speed: float,
        fox_speed_mult: float = 1.0,
        fox_catchup_mult: float = 1.0,
        game_speed_mult: float = 1.0,
        distance_m: float = 0.0,
    ) -> None:
        self.anim_time += dt
        self.just_snarled = False
        self.just_lunged = False

        if self.bounce_offset > 0.0:
            self.bounce_offset = max(0.0, self.bounce_offset - dt * 28.0)

        if self.catching:
            self.catch_timer += dt
            self.state = self.STATE_LUNGE
            if self.catch_timer >= settings.FOX_CATCH_ANIM_TIME:
                self.catch_complete = True
            return

        if self.hop_timer > 0.0:
            self.hop_timer = max(0.0, self.hop_timer - dt)

        if self.repellent_timer > 0.0:
            self.repellent_timer = max(0.0, self.repellent_timer - dt)
        else:
            # Constant speed before 1 km (1000 m); gradually increases only after 1 km
            extra_m = max(0.0, distance_m - settings.FOX_RAMP_START_M)
            ramp = min(5.5, extra_m * settings.FOX_KM_RAMP)
            raw_speed = (self.base_chase_speed * fox_speed_mult + ramp) * game_speed_mult
            capped = min(raw_speed, scroll_speed * settings.FOX_SPEED_CAP_RATIO)
            self.last_chase_speed = capped
            self.gap = max(0.0, self.gap - capped * fox_catchup_mult * dt)

            # 5-second clean run recovery
            self.clean_run_timer += dt
            if self.clean_run_timer >= settings.FOX_CLEAN_RUN_INTERVAL:
                self.clean_run_timer -= settings.FOX_CLEAN_RUN_INTERVAL
                self.gap = min(self.max_gap, self.gap + settings.FOX_CLEAN_RUN_RECOVERY)

        # Update fox animation state
        if self.gap <= 0.0:
            self.start_catch()
        elif self.is_snarling:
            if not self.snarl_triggered:
                self.snarl_triggered = True
                self.just_snarled = True
            self.state = self.STATE_SNARL
        elif self.hop_timer > 0.0:
            self.snarl_triggered = False
            self.state = self.STATE_HOP
        else:
            self.snarl_triggered = False
            self.state = self.STATE_RUN

    def get_frame_index(self) -> int:
        if self.state == self.STATE_RUN:
            return int(self.anim_time * 10.0) % 4
        if self.state == self.STATE_SNARL:
            return int(self.anim_time * 8.0) % 2
        if self.state == self.STATE_LUNGE:
            return int(self.anim_time * 6.0) % 2
        if self.state == self.STATE_HOP:
            return 0 if self.hop_timer > 0.14 else 1
        return 0

    def get_hop_offset(self) -> float:
        if self.hop_timer <= 0.0:
            return 0.0
        t = self.hop_timer / 0.28
        return 4.0 * 7.0 * t * (1.0 - t)
