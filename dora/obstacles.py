"""Obstacle definitions, fair pattern-based spawner, and fairness verifier."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import pygame

from dora import settings
from dora.stages import STAGES, StageDef


# Canonical specs: (width, height, escape_action, elevated, color)
OBSTACLE_SPECS: Dict[str, Tuple[int, int, str, bool, Tuple[int, int, int]]] = {
    "log": (18, 12, "jump", False, (128, 78, 38)),
    "fallen_tree": (26, 14, "jump", False, (112, 70, 38)),
    "rock": (16, 14, "jump", False, (118, 124, 134)),
    "branch": (22, 16, "slide", True, (104, 68, 34)),
    "fence": (20, 14, "jump", False, (164, 114, 58)),
    "haystack": (18, 15, "jump", False, (224, 182, 62)),
    "cart": (22, 15, "jump", False, (148, 86, 44)),
    "cactus": (18, 20, "jump", False, (58, 152, 72)),
    "root": (18, 12, "jump", False, (124, 72, 82)),
    "floating_platform": (24, 14, "slide", True, (224, 136, 178)),
    "water_pit": (26, 8, "lane", False, (48, 128, 172)),
    "poison_plant": (18, 18, "lane", False, (112, 206, 68)),
    "broken_bridge": (20, 11, "jump", False, (108, 82, 56)),
    "barrel": (15, 14, "jump", False, (138, 84, 42)),
    "crate": (16, 14, "jump", False, (168, 118, 66)),
    "fallen_branch": (22, 13, "jump", False, (76, 64, 96)),
    "shadow": (22, 17, "slide", True, (36, 26, 68)),
    # Minecraft biome-specific obstacles
    "bamboo_cluster": (18, 22, "jump", False, (84, 168, 62)),
    "sandstone_block": (18, 15, "jump", False, (224, 188, 114)),
    "snow_drift": (22, 12, "jump", False, (228, 240, 250)),
    "ice_spike": (16, 20, "jump", False, (108, 202, 244)),
    "terracotta_pillar": (18, 19, "jump", False, (186, 88, 54)),
    "acacia_log": (20, 12, "jump", False, (112, 102, 92)),
    "nether_brick": (18, 18, "jump", False, (68, 28, 36)),
    "magma_block": (18, 14, "jump", False, (124, 42, 26)),
    "lava_pool": (26, 8, "lane", False, (248, 112, 24)),
    "dripstone": (18, 16, "slide", True, (132, 104, 86)),
    "glow_vine": (18, 16, "slide", True, (68, 148, 72)),
    "frozen_icicle": (20, 16, "slide", True, (152, 224, 252)),
    "end_crystal": (18, 21, "jump", False, (216, 102, 252)),
    "shulker_box": (16, 15, "jump", False, (152, 102, 168)),
}


@dataclass
class Obstacle:
    """Single obstacle placed on one lane."""

    kind: str
    lane: int
    x: float
    width: int
    height: int
    escape: str  # "jump", "slide", or "lane"
    elevated: bool = False
    hit: bool = False
    color: Tuple[int, int, int] = settings.COLOR_OBS_DEFAULT

    def get_hitbox(self) -> pygame.Rect:
        base_y = settings.LANE_Y[self.lane]
        if self.elevated:
            bottom = base_y - 10
            top = bottom - self.height
        elif self.kind in ("water_pit", "lava_pool"):
            bottom = base_y + 2
            top = base_y - self.height + 2
        else:
            bottom = base_y
            top = bottom - self.height
        return pygame.Rect(int(self.x), int(top), int(self.width), int(self.height))


def make_obstacle(kind: str, lane: int, x: float) -> Obstacle:
    w, h, esc, elev, col = OBSTACLE_SPECS.get(kind, (18, 14, "jump", False, settings.COLOR_OBS_DEFAULT))
    return Obstacle(kind=kind, lane=lane, x=x, width=w, height=h, escape=esc, elevated=elev, color=col)


def window_has_safe_path(
    window_obstacles: List[Obstacle],
    min_same_lane_gap: float = settings.MIN_SAME_LANE_GAP,
    min_landing_gap: float = settings.MIN_LANDING_GAP,
) -> bool:
    """Verify mathematically that a spawn window has at least one fair safe path.

    Rules verified:
    1. Never block all lanes with `lane`-only hazards (water_pit / poison_plant / lava_pool).
    2. At least one lane is either completely clear OR contains only jump/slide obstacles
       spaced by >= `min_same_lane_gap` (same escape) and >= `min_landing_gap` (jump landing).
    3. Every obstacle in the window that requires `lane` change leaves at least one lane clear
       at that X range.
    """
    if not window_obstacles:
        return True

    by_lane: List[List[Obstacle]] = [[] for _ in range(settings.NUM_LANES)]
    for obs in window_obstacles:
        by_lane[obs.lane].append(obs)
    for lane_obs in by_lane:
        lane_obs.sort(key=lambda o: o.x)

    # Check lane-only hazards always leave at least one clear lane overlapping in X
    for obs in window_obstacles:
        if obs.escape == "lane":
            open_exists = False
            for lane in range(settings.NUM_LANES):
                if lane == obs.lane:
                    continue
                overlaps = any(
                    not (other.x + other.width + 8 < obs.x or other.x > obs.x + obs.width + 8)
                    for other in by_lane[lane]
                )
                if not overlaps:
                    open_exists = True
                    break
            if not open_exists:
                return False

    # Check at least one lane has a traversable path
    for lane in range(settings.NUM_LANES):
        lane_obs = by_lane[lane]
        if not lane_obs:
            return True
        if any(o.escape == "lane" for o in lane_obs):
            continue
        lane_ok = True
        for i in range(1, len(lane_obs)):
            prev, curr = lane_obs[i - 1], lane_obs[i]
            gap = curr.x - (prev.x + prev.width)
            if prev.escape == curr.escape and gap < min_same_lane_gap - 1e-6:
                lane_ok = False
                break
            if prev.escape == "jump" and gap < min_landing_gap - 1e-6:
                lane_ok = False
                break
        if lane_ok:
            return True
    return False


class ObstacleSpawner:
    """Fair, stage-weighted, pattern-based obstacle spawner with smooth pacing."""

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self.rng = rng or random.Random()
        self.obstacles: List[Obstacle] = []
        self.distance_since_spawn: float = 0.0
        self.next_spawn_gap: float = 210.0
        self.windows_spawned: int = 0
        self.world_x: float = 0.0
        self.last_window_safe_lane: int = 1
        self.last_spawn_x: float = 0.0

    def reset(self) -> None:
        self.obstacles.clear()
        self.distance_since_spawn = 0.0
        self.next_spawn_gap = 210.0
        self.windows_spawned = 0
        self.world_x = 0.0
        self.last_window_safe_lane = 1
        self.last_spawn_x = 0.0

    def update(
        self,
        dt: float,
        scroll_speed: float,
        gap_multiplier: float = 1.0,
        stage: Optional[StageDef] = None,
    ) -> List[Obstacle]:
        """Advance obstacles and spawn a new fair pattern when window distance is reached."""
        stage = stage or STAGES[0]
        move = scroll_speed * dt
        self.world_x += move
        for obs in self.obstacles:
            obs.x -= move
        self.obstacles = [o for o in self.obstacles if o.x + o.width > -50]

        spawned: List[Obstacle] = []
        self.distance_since_spawn += move
        if self.distance_since_spawn >= self.next_spawn_gap:
            self.distance_since_spawn = 0.0
            spawn_x = float(settings.INTERNAL_WIDTH + 32)
            spawned = self.generate_window(spawn_x, scroll_speed, gap_multiplier, stage)
            # Enforce cross-window clearance against existing tail obstacles on the track
            min_cross_gap = max(settings.MIN_LANDING_GAP * 0.72, 145.0 * gap_multiplier)
            filtered: List[Obstacle] = []
            for obs in spawned:
                too_close = any(
                    ex.lane == obs.lane and (obs.x - (ex.x + ex.width)) < min_cross_gap
                    for ex in self.obstacles
                )
                if not too_close:
                    filtered.append(obs)
            if not filtered and spawned:
                # Place one guaranteed readable obstacle shifted slightly further right
                lead = spawned[0]
                lead.x = max(lead.x, spawn_x + 48.0)
                filtered = [lead]
            spawned = filtered
            self.obstacles.extend(spawned)
            self.windows_spawned += 1

            # Generous, comfortable spacing between consecutive patterns
            base_window = scroll_speed * settings.SPAWN_WINDOW_SECONDS * 0.85
            min_gap = max(settings.MIN_LANDING_GAP, settings.MIN_SAME_LANE_GAP * gap_multiplier * 0.82)
            self.next_spawn_gap = max(min_gap, base_window) * self.rng.uniform(0.96, 1.24)
        return spawned

    def _pick_by_escape(self, stage: StageDef, escape: str) -> str:
        matches = [k for k in stage.obstacles if OBSTACLE_SPECS[k][2] == escape]
        if matches:
            return self.rng.choice(matches)
        # Safe cross-stage fallback matching requested escape type
        if escape == "slide":
            return self.rng.choice(["branch", "floating_platform", "shadow"])
        if escape == "lane":
            return self.rng.choice(["water_pit", "poison_plant"])
        return self.rng.choice([k for k in stage.obstacles if OBSTACLE_SPECS[k][2] == "jump"] or ["log"])

    def _pick_pattern(self, stage: StageDef) -> str:
        patterns = list(stage.pattern_weights.keys())
        weights = list(stage.pattern_weights.values())
        return self.rng.choices(patterns, weights=weights, k=1)[0]

    def generate_window(
        self,
        spawn_x: float,
        scroll_speed: float,
        gap_multiplier: float,
        stage: StageDef,
    ) -> List[Obstacle]:
        """Generate one fair, well-spaced pattern window guaranteed to pass `window_has_safe_path`."""
        # Ease players in gently during the first 3 spawn windows of a run
        if self.windows_spawned < 3 and self.world_x > 0.0:
            pattern = "single"
        else:
            pattern = self._pick_pattern(stage)
        min_same = settings.MIN_SAME_LANE_GAP * gap_multiplier
        min_land = settings.MIN_LANDING_GAP
        # Alternate safe lane smoothly so the player gets a pleasant zig-zag rhythm
        if self.rng.random() < 0.72:
            safe_lane = (self.last_window_safe_lane + 1) % settings.NUM_LANES
        else:
            safe_lane = self.rng.randrange(settings.NUM_LANES)
        result: List[Obstacle] = []

        if pattern == "single":
            lane = self.rng.choice([l for l in range(settings.NUM_LANES) if l != safe_lane])
            kind = self.rng.choice(stage.obstacles)
            result.append(make_obstacle(kind, lane, spawn_x))

        elif pattern == "double":
            for i, lane in enumerate(l for l in range(settings.NUM_LANES) if l != safe_lane):
                kind = self.rng.choice(stage.obstacles)
                result.append(make_obstacle(kind, lane, spawn_x + i * 28.0))

        elif pattern == "jump_row":
            both = self.rng.random() < 0.25
            lanes = list(range(settings.NUM_LANES)) if both else [l for l in range(settings.NUM_LANES) if l != safe_lane]
            for i, lane in enumerate(lanes):
                kind = self._pick_by_escape(stage, "jump")
                # Slight stagger keeps silhouette readable on 2-lane jump rows
                stagger = 0.0 if (not both or i == 0) else 6.0
                result.append(make_obstacle(kind, lane, spawn_x + stagger))

        elif pattern == "slide_row":
            both = self.rng.random() < 0.25
            lanes = list(range(settings.NUM_LANES)) if both else [l for l in range(settings.NUM_LANES) if l != safe_lane]
            for i, lane in enumerate(lanes):
                kind = self._pick_by_escape(stage, "slide")
                stagger = 0.0 if (not both or i == 0) else 6.0
                result.append(make_obstacle(kind, lane, spawn_x + stagger))

        elif pattern == "lane_hazard":
            hazard_lanes = [l for l in range(settings.NUM_LANES) if l != safe_lane]
            max_cnt = max(1, len(hazard_lanes))
            count = self.rng.randint(1, max_cnt)
            for lane in self.rng.sample(hazard_lanes, k=count):
                kind = self._pick_by_escape(stage, "lane")
                result.append(make_obstacle(kind, lane, spawn_x))

        else:  # "mixed"
            other_lanes = [l for l in range(settings.NUM_LANES) if l != safe_lane]
            self.rng.shuffle(other_lanes)
            if other_lanes:
                result.append(make_obstacle(self._pick_by_escape(stage, "jump"), other_lanes[0], spawn_x))
            if len(other_lanes) > 1:
                result.append(make_obstacle(self._pick_by_escape(stage, "slide"), other_lanes[1], spawn_x + 42.0))

        # Final safety guarantee: never emit an unfair window
        if not window_has_safe_path(result, min_same, min_land):
            # Fall back to single guaranteed safe block leaving safe_lane open
            lane = (safe_lane + 1) % settings.NUM_LANES
            result = [make_obstacle(self._pick_by_escape(stage, "jump"), lane, spawn_x)]

        self.last_window_safe_lane = safe_lane
        self.last_spawn_x = spawn_x
        return result
