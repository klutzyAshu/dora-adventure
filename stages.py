"""Stage definitions (6 themed stages) and progression/loop helpers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class StageDef:
    index: int
    id: str
    name: str
    unlock_m: int
    difficulty_mult: float
    music_id: str
    # Obstacle kinds and pattern weights
    obstacles: Tuple[str, ...]
    pattern_weights: Dict[str, int]
    # Theme palettes
    sky_top: Tuple[int, int, int]
    sky_bottom: Tuple[int, int, int]
    far_color: Tuple[int, int, int]
    mid_color: Tuple[int, int, int]
    near_color: Tuple[int, int, int]
    ground_color: Tuple[int, int, int]
    lane_color: Tuple[int, int, int]
    accent_color: Tuple[int, int, int]
    # Retro 16-color anchor palette
    retro_sky: Tuple[int, int, int]
    retro_ground: Tuple[int, int, int]
    particle_type: str  # "leaf", "dust", "petal", "mist", "spark", "firefly"


STAGES: List[StageDef] = [
    StageDef(
        index=0,
        id="jungle",
        name="Green Jungle",
        unlock_m=0,
        difficulty_mult=1.00,
        music_id="jungle",
        obstacles=("log", "rock", "branch"),
        pattern_weights={"single": 3, "double": 3, "jump_row": 2, "slide_row": 2, "mixed": 2},
        sky_top=(46, 128, 152),
        sky_bottom=(134, 206, 158),
        far_color=(36, 98, 66),
        mid_color=(46, 122, 62),
        near_color=(28, 86, 42),
        ground_color=(72, 114, 52),
        lane_color=(112, 154, 78),
        accent_color=(168, 224, 92),
        retro_sky=(48, 136, 112),
        retro_ground=(44, 96, 40),
        particle_type="leaf",
    ),
    StageDef(
        index=1,
        id="plains",
        name="Golden Plains",
        unlock_m=400,
        difficulty_mult=1.05,
        music_id="plains",
        obstacles=("fence", "haystack", "cart"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 1, "mixed": 2},
        sky_top=(86, 148, 218),
        sky_bottom=(248, 212, 142),
        far_color=(196, 164, 82),
        mid_color=(224, 178, 68),
        near_color=(164, 122, 42),
        ground_color=(178, 140, 62),
        lane_color=(214, 178, 92),
        accent_color=(250, 228, 128),
        retro_sky=(104, 168, 224),
        retro_ground=(168, 128, 48),
        particle_type="dust",
    ),
    StageDef(
        index=2,
        id="cherry",
        name="Cherry Blossom Forest",
        unlock_m=900,
        difficulty_mult=1.10,
        music_id="cherry",
        obstacles=("root", "floating_platform"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 2, "slide_row": 3, "mixed": 3},
        sky_top=(182, 142, 212),
        sky_bottom=(252, 210, 222),
        far_color=(192, 128, 164),
        mid_color=(238, 148, 182),
        near_color=(122, 72, 92),
        ground_color=(138, 108, 118),
        lane_color=(198, 152, 168),
        accent_color=(255, 198, 218),
        retro_sky=(214, 164, 198),
        retro_ground=(120, 88, 104),
        particle_type="petal",
    ),
    StageDef(
        index=3,
        id="swamp",
        name="Dark Swamp",
        unlock_m=1500,
        difficulty_mult=1.15,
        music_id="swamp",
        obstacles=("water_pit", "poison_plant", "broken_bridge"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 1, "lane_hazard": 5, "mixed": 2},
        sky_top=(32, 54, 48),
        sky_bottom=(74, 104, 88),
        far_color=(36, 62, 54),
        mid_color=(48, 78, 62),
        near_color=(28, 48, 36),
        ground_color=(64, 72, 48),
        lane_color=(96, 102, 70),
        accent_color=(132, 206, 98),
        retro_sky=(36, 68, 56),
        retro_ground=(52, 64, 44),
        particle_type="mist",
    ),
    StageDef(
        index=4,
        id="village",
        name="Forgotten Village",
        unlock_m=2200,
        difficulty_mult=1.20,
        music_id="village",
        obstacles=("barrel", "crate", "cart"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 1, "mixed": 3},
        sky_top=(78, 72, 104),
        sky_bottom=(212, 154, 114),
        far_color=(96, 78, 84),
        mid_color=(124, 92, 74),
        near_color=(82, 58, 46),
        ground_color=(108, 92, 76),
        lane_color=(148, 128, 106),
        accent_color=(244, 196, 98),
        retro_sky=(96, 80, 108),
        retro_ground=(96, 78, 64),
        particle_type="spark",
    ),
    StageDef(
        index=5,
        id="midnight",
        name="Midnight Forest",
        unlock_m=3000,
        difficulty_mult=1.25,
        music_id="midnight",
        obstacles=("fallen_branch", "shadow"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 2, "slide_row": 3, "mixed": 3},
        sky_top=(12, 18, 42),
        sky_bottom=(36, 48, 86),
        far_color=(20, 28, 58),
        mid_color=(26, 36, 68),
        near_color=(14, 22, 42),
        ground_color=(32, 40, 62),
        lane_color=(56, 68, 98),
        accent_color=(172, 248, 148),
        retro_sky=(16, 22, 52),
        retro_ground=(28, 36, 56),
        particle_type="firefly",
    ),
]


def get_stage(index: int) -> StageDef:
    return STAGES[max(0, min(len(STAGES) - 1, index))]


def stage_for_distance(distance_m: float) -> Tuple[int, int, float]:
    """Return (stage_index, loop_count, loop_difficulty_multiplier) for distance in metres.

    After stage 6 (3000m+), loop stages 2..6 (indices 1..5) every 700m,
    increasing difficulty multiplier by 10% per loop.
    """
    if distance_m < STAGES[-1].unlock_m:
        chosen = 0
        for s in STAGES:
            if distance_m >= s.unlock_m:
                chosen = s.index
        return chosen, 0, STAGES[chosen].difficulty_mult

    # Stage 6 runs from 3000m to 3700m before looping stages 2..6
    extra = distance_m - STAGES[-1].unlock_m
    if extra < 700.0:
        return 5, 0, STAGES[5].difficulty_mult

    loop_dist = extra - 700.0
    segment_len = 600.0
    loop_seq = (1, 2, 3, 4, 5)  # Stages 2 through 6
    step = int(loop_dist // segment_len)
    loop_count = 1 + (step // len(loop_seq))
    stage_idx = loop_seq[step % len(loop_seq)]
    mult = STAGES[stage_idx].difficulty_mult * (1.0 + 0.10 * loop_count)
    return stage_idx, loop_count, mult
