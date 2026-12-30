"""Biome definitions (14 Minecraft-inspired biomes) and progression/loop helpers."""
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
    obstacles: Tuple[str, ...]
    pattern_weights: Dict[str, int]
    sky_top: Tuple[int, int, int]
    sky_bottom: Tuple[int, int, int]
    far_color: Tuple[int, int, int]
    mid_color: Tuple[int, int, int]
    near_color: Tuple[int, int, int]
    ground_color: Tuple[int, int, int]
    lane_color: Tuple[int, int, int]
    accent_color: Tuple[int, int, int]
    retro_sky: Tuple[int, int, int]
    retro_ground: Tuple[int, int, int]
    particle_type: str  # "leaf", "dust", "petal", "mist", "spark", "firefly", "snow", "ember", "ender", "spore"
    subtitle: str = ""


STAGES: List[StageDef] = [
    StageDef(
        index=0,
        id="jungle",
        name="Green Jungle",
        unlock_m=0,
        difficulty_mult=1.00,
        music_id="jungle",
        obstacles=("log", "fallen_tree", "bamboo_cluster", "rock", "branch"),
        pattern_weights={"single": 3, "double": 2, "jump_row": 2, "slide_row": 2, "mixed": 2},
        sky_top=(42, 126, 152),
        sky_bottom=(138, 212, 162),
        far_color=(34, 98, 66),
        mid_color=(46, 128, 62),
        near_color=(26, 86, 42),
        ground_color=(68, 118, 48),
        lane_color=(118, 154, 78),
        accent_color=(168, 226, 92),
        retro_sky=(48, 136, 112),
        retro_ground=(44, 96, 40),
        particle_type="leaf",
        subtitle="Bamboo & Canopy Trails",
    ),
    StageDef(
        index=1,
        id="plains",
        name="Golden Plains",
        unlock_m=300,
        difficulty_mult=1.04,
        music_id="plains",
        obstacles=("fence", "haystack", "cart", "log"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 1, "mixed": 2},
        sky_top=(86, 152, 224),
        sky_bottom=(248, 216, 148),
        far_color=(172, 168, 86),
        mid_color=(218, 182, 72),
        near_color=(158, 122, 46),
        ground_color=(142, 156, 64),
        lane_color=(208, 178, 102),
        accent_color=(252, 232, 122),
        retro_sky=(104, 168, 224),
        retro_ground=(138, 148, 56),
        particle_type="dust",
        subtitle="Sunlit Meadows & Windmills",
    ),
    StageDef(
        index=2,
        id="cherry",
        name="Cherry Blossom Grove",
        unlock_m=650,
        difficulty_mult=1.07,
        music_id="cherry",
        obstacles=("root", "floating_platform", "log"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 2, "slide_row": 3, "mixed": 3},
        sky_top=(182, 142, 214),
        sky_bottom=(254, 212, 224),
        far_color=(194, 130, 168),
        mid_color=(242, 152, 186),
        near_color=(122, 72, 92),
        ground_color=(128, 114, 118),
        lane_color=(204, 158, 174),
        accent_color=(255, 202, 222),
        retro_sky=(214, 164, 198),
        retro_ground=(120, 88, 104),
        particle_type="petal",
        subtitle="Falling Petals & Torii Paths",
    ),
    StageDef(
        index=3,
        id="desert",
        name="Desert Dunes",
        unlock_m=1000,
        difficulty_mult=1.10,
        music_id="desert",
        obstacles=("cactus", "sandstone_block", "rock"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 0, "mixed": 2},
        sky_top=(72, 148, 218),
        sky_bottom=(248, 212, 132),
        far_color=(214, 178, 108),
        mid_color=(228, 188, 112),
        near_color=(186, 142, 76),
        ground_color=(216, 184, 114),
        lane_color=(238, 210, 142),
        accent_color=(252, 234, 168),
        retro_sky=(124, 178, 224),
        retro_ground=(206, 170, 98),
        particle_type="dust",
        subtitle="Pyramids & Saguaro Sands",
    ),
    StageDef(
        index=4,
        id="swamp",
        name="Dark Swamp",
        unlock_m=1350,
        difficulty_mult=1.13,
        music_id="swamp",
        obstacles=("water_pit", "poison_plant", "broken_bridge"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 1, "lane_hazard": 5, "mixed": 2},
        sky_top=(32, 54, 48),
        sky_bottom=(76, 108, 90),
        far_color=(36, 62, 54),
        mid_color=(48, 82, 64),
        near_color=(28, 48, 36),
        ground_color=(62, 74, 48),
        lane_color=(96, 106, 72),
        accent_color=(138, 212, 102),
        retro_sky=(36, 68, 56),
        retro_ground=(52, 64, 44),
        particle_type="mist",
        subtitle="Witch Huts & Murky Pools",
    ),
    StageDef(
        index=5,
        id="taiga",
        name="Snowy Taiga",
        unlock_m=1700,
        difficulty_mult=1.16,
        music_id="taiga",
        obstacles=("snow_drift", "fallen_tree", "ice_spike", "frozen_icicle"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 3, "slide_row": 2, "mixed": 2},
        sky_top=(88, 128, 168),
        sky_bottom=(198, 224, 244),
        far_color=(122, 152, 178),
        mid_color=(44, 84, 72),
        near_color=(28, 58, 52),
        ground_color=(208, 224, 238),
        lane_color=(172, 198, 218),
        accent_color=(244, 250, 255),
        retro_sky=(108, 148, 188),
        retro_ground=(196, 214, 228),
        particle_type="snow",
        subtitle="Spruce Pines & Powder Snow",
    ),
    StageDef(
        index=6,
        id="badlands",
        name="Mesa Badlands",
        unlock_m=2050,
        difficulty_mult=1.19,
        music_id="badlands",
        obstacles=("terracotta_pillar", "cactus", "cart", "broken_bridge"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 0, "mixed": 2},
        sky_top=(148, 92, 68),
        sky_bottom=(244, 174, 112),
        far_color=(182, 88, 54),
        mid_color=(158, 72, 46),
        near_color=(124, 56, 36),
        ground_color=(196, 108, 58),
        lane_color=(220, 142, 82),
        accent_color=(248, 198, 116),
        retro_sky=(178, 112, 76),
        retro_ground=(174, 94, 48),
        particle_type="dust",
        subtitle="Terracotta Canyons & Mines",
    ),
    StageDef(
        index=7,
        id="savanna",
        name="Savanna Plateau",
        unlock_m=2400,
        difficulty_mult=1.22,
        music_id="savanna",
        obstacles=("acacia_log", "haystack", "rock", "fence"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 3, "slide_row": 1, "mixed": 2},
        sky_top=(126, 112, 168),
        sky_bottom=(248, 168, 92),
        far_color=(168, 116, 68),
        mid_color=(138, 102, 52),
        near_color=(98, 72, 36),
        ground_color=(154, 134, 62),
        lane_color=(196, 164, 92),
        accent_color=(248, 206, 98),
        retro_sky=(168, 128, 98),
        retro_ground=(146, 124, 54),
        particle_type="dust",
        subtitle="Acacia Canopy at Dusk",
    ),
    StageDef(
        index=8,
        id="village",
        name="Forgotten Village",
        unlock_m=2750,
        difficulty_mult=1.25,
        music_id="village",
        obstacles=("barrel", "crate", "cart", "fence"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 3, "slide_row": 1, "mixed": 3},
        sky_top=(76, 70, 104),
        sky_bottom=(214, 156, 116),
        far_color=(96, 78, 84),
        mid_color=(124, 92, 74),
        near_color=(82, 58, 46),
        ground_color=(112, 94, 78),
        lane_color=(152, 132, 110),
        accent_color=(248, 204, 102),
        retro_sky=(96, 80, 108),
        retro_ground=(96, 78, 64),
        particle_type="spark",
        subtitle="Lanterns & Market Stalls",
    ),
    StageDef(
        index=9,
        id="nether",
        name="Crimson Nether",
        unlock_m=3100,
        difficulty_mult=1.28,
        music_id="nether",
        obstacles=("nether_brick", "magma_block", "lava_pool"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 2, "lane_hazard": 4, "mixed": 2},
        sky_top=(48, 12, 18),
        sky_bottom=(142, 34, 28),
        far_color=(78, 22, 26),
        mid_color=(112, 28, 30),
        near_color=(56, 18, 22),
        ground_color=(96, 32, 34),
        lane_color=(128, 48, 42),
        accent_color=(252, 146, 52),
        retro_sky=(68, 16, 22),
        retro_ground=(88, 26, 28),
        particle_type="ember",
        subtitle="Basalt Arches & Lava Falls",
    ),
    StageDef(
        index=10,
        id="lush_caves",
        name="Lush Caves",
        unlock_m=3450,
        difficulty_mult=1.31,
        music_id="lush_caves",
        obstacles=("dripstone", "glow_vine", "root", "water_pit"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 1, "slide_row": 4, "lane_hazard": 3, "mixed": 2},
        sky_top=(18, 34, 30),
        sky_bottom=(46, 86, 68),
        far_color=(32, 58, 46),
        mid_color=(54, 108, 66),
        near_color=(34, 68, 48),
        ground_color=(62, 104, 58),
        lane_color=(102, 122, 86),
        accent_color=(248, 214, 98),
        retro_sky=(24, 46, 40),
        retro_ground=(52, 88, 48),
        particle_type="spore",
        subtitle="Glow Berries & Dripstone",
    ),
    StageDef(
        index=11,
        id="midnight",
        name="Midnight Forest",
        unlock_m=3800,
        difficulty_mult=1.34,
        music_id="midnight",
        obstacles=("fallen_branch", "fallen_tree", "shadow"),
        pattern_weights={"single": 2, "double": 3, "jump_row": 2, "slide_row": 3, "mixed": 3},
        sky_top=(12, 18, 42),
        sky_bottom=(36, 48, 86),
        far_color=(20, 28, 58),
        mid_color=(26, 36, 68),
        near_color=(14, 22, 42),
        ground_color=(32, 40, 62),
        lane_color=(58, 72, 104),
        accent_color=(172, 248, 148),
        retro_sky=(16, 22, 52),
        retro_ground=(28, 36, 56),
        particle_type="firefly",
        subtitle="Moonlit Oaks & Fireflies",
    ),
    StageDef(
        index=12,
        id="ice_spikes",
        name="Ice Spikes Tundra",
        unlock_m=4150,
        difficulty_mult=1.37,
        music_id="ice_spikes",
        obstacles=("ice_spike", "snow_drift", "frozen_icicle"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 3, "slide_row": 3, "mixed": 2},
        sky_top=(26, 48, 92),
        sky_bottom=(132, 206, 238),
        far_color=(82, 152, 208),
        mid_color=(112, 192, 236),
        near_color=(64, 132, 188),
        ground_color=(194, 230, 248),
        lane_color=(148, 204, 236),
        accent_color=(142, 250, 232),
        retro_sky=(42, 78, 132),
        retro_ground=(174, 214, 236),
        particle_type="snow",
        subtitle="Aurora & Glacial Spires",
    ),
    StageDef(
        index=13,
        id="the_end",
        name="The End Void",
        unlock_m=4500,
        difficulty_mult=1.40,
        music_id="the_end",
        obstacles=("end_crystal", "shulker_box", "shadow"),
        pattern_weights={"single": 2, "double": 2, "jump_row": 3, "slide_row": 2, "mixed": 3},
        sky_top=(14, 8, 28),
        sky_bottom=(46, 22, 68),
        far_color=(28, 16, 48),
        mid_color=(42, 24, 62),
        near_color=(20, 12, 34),
        ground_color=(208, 204, 152),
        lane_color=(172, 168, 122),
        accent_color=(224, 112, 252),
        retro_sky=(18, 10, 34),
        retro_ground=(188, 184, 136),
        particle_type="ender",
        subtitle="Obsidian Towers & Void",
    ),
]

LOOP_START_DISTANCE_M = 5000.0
LOOP_SEGMENT_M = 500.0


def get_stage(index: int) -> StageDef:
    return STAGES[max(0, min(len(STAGES) - 1, index))]


def stage_for_distance(distance_m: float) -> Tuple[int, int, float]:
    """Return (stage_index, loop_count, loop_difficulty_multiplier) for distance in metres.

    Progresses through all 14 biomes up to 5000m, then loops biomes 2..14 every 500m
    with +10% difficulty multiplier per loop.
    """
    if distance_m < STAGES[-1].unlock_m:
        chosen = 0
        for s in STAGES:
            if distance_m >= s.unlock_m:
                chosen = s.index
        return chosen, 0, STAGES[chosen].difficulty_mult

    if distance_m < LOOP_START_DISTANCE_M:
        return len(STAGES) - 1, 0, STAGES[-1].difficulty_mult

    loop_dist = distance_m - LOOP_START_DISTANCE_M
    loop_seq = tuple(range(1, len(STAGES)))
    step = int(loop_dist // LOOP_SEGMENT_M)
    loop_count = 1 + (step // len(loop_seq))
    stage_idx = loop_seq[step % len(loop_seq)]
    mult = STAGES[stage_idx].difficulty_mult * (1.0 + 0.10 * loop_count)
    return stage_idx, loop_count, mult
