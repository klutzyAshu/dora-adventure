"""Core constants, paths, palette defaults, and difficulty tables."""
from __future__ import annotations

import os
from pathlib import Path

GAME_TITLE = "Dora's Adventure - The Endless Escape"
GAME_VERSION = "1.0.0"

# Paths (repo root sits one level above the dora/ package)
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
SKINS_DIR = ASSETS_DIR / "skins"
DATA_DIR = BASE_DIR / "data"
SETTINGS_PATH = DATA_DIR / "settings.json"
SAVE_PATH = DATA_DIR / "save.json"

# Canonical logical coordinate space (matches 8-bit internal resolution)
INTERNAL_WIDTH = 320
INTERNAL_HEIGHT = 180

# Default window size (16:9 multiple of 320x180)
DEFAULT_WINDOW_WIDTH = 960
DEFAULT_WINDOW_HEIGHT = 540
TARGET_FPS = 60

# Two-lane track geometry in logical pixels
HORIZON_Y = 104
PATH_TOP_Y = 108
PATH_BOTTOM_Y = 178
LANE_Y = (132, 158)  # Top, Bottom ground baseline Y
NUM_LANES = 2
LANE_SWITCH_TIME = 0.11  # seconds

# Player physics (logical pixels)
PLAYER_SCREEN_X = 92.0
PLAYER_WIDTH = 16
PLAYER_HEIGHT = 24
PLAYER_HITBOX_SCALE = 0.70
JUMP_AIRTIME = 0.60
JUMP_PEAK_HEIGHT = 56.0
SLIDE_DURATION = 0.50
SLIDE_HEIGHT_SCALE = 0.50
HIT_STUN_TIME = 0.45
LAND_TIME = 0.12
INVULN_AFTER_HIT = 1.0

# Speed and distance (calm start, gradual comfortable ramp — never frantic!)
PIXELS_PER_METER = 10.0
SPEED_RAMP_PER_SEC = 1.35
MAX_SCROLL_SPEED = 182.0
STAGE_SPEED_BONUS = 0.018

# Random biome switching & seamless crossfade blending (no gameplay pause/slowdown)
BIOME_SEGMENT_M = 350.0
BIOME_BLEND_DURATION = 2.2
BIOME_SLOWDOWN_DURATION = 0.0
BIOME_SLOWDOWN_MIN_MULT = 1.0

# Fox parameters (constant speed before 1 km; gradual ramp after 1 km!)
FOX_MAX_GAP = 400.0
FOX_START_GAP = 270.0
FOX_HIT_PENALTY = 70.0
FOX_CLEAN_RUN_INTERVAL = 5.0
FOX_CLEAN_RUN_RECOVERY = 30.0
FOX_RAMP_START_M = 1000.0
FOX_KM_RAMP = 0.0022
FOX_SURVIVAL_RAMP = 0.04  # kept for legacy reference
FOX_SPEED_CAP_RATIO = 1.8
FOX_SNARL_GAP = 60.0
FOX_CATCH_ANIM_TIME = 1.2

# Special Boost (charged by collecting coins without spending them!)
SPECIAL_BOOST_COINS = 20
SPECIAL_BOOST_DURATION = 5.0
SPECIAL_BOOST_SPEED_MULT = 1.42
SPECIAL_BOOST_PUSHBACK = 120.0

# Obstacles & fairness
SPAWN_WINDOW_SECONDS = 1.75
MIN_SAME_LANE_GAP = 240.0
MIN_LANDING_GAP = 195.0

# Difficulty definitions (Section 4.2)
DIFFICULTIES = {
    "easy": {
        "label": "Easy",
        "gap_multiplier": 1.55,
        "fox_speed_mult": 0.78,
        "fox_catchup_mult": 0.45,
        "start_speed": 86.0,
    },
    "normal": {
        "label": "Normal",
        "gap_multiplier": 1.15,
        "fox_speed_mult": 0.96,
        "fox_catchup_mult": 0.90,
        "start_speed": 102.0,
    },
    "hard": {
        "label": "Hard",
        "gap_multiplier": 0.85,
        "fox_speed_mult": 1.18,
        "fox_catchup_mult": 1.35,
        "start_speed": 118.0,
    },
}

GAME_SPEEDS = {
    "slow": 0.75,
    "normal": 1.0,
    "fast": 1.25,
}

# Graphics mode definitions
GRAPHICS_MODES = {
    "retro8": {
        "label": "8-bit Retro",
        "internal_size": (320, 180),
        "nearest": True,
    },
    "classic16": {
        "label": "16-bit Classic",
        "internal_size": (480, 270),
        "nearest": True,
    },
    "modern": {
        "label": "Modern Cartoon",
        "internal_size": None,  # Native window size
        "nearest": False,
    },
}

# Default colors (RGB)
COLOR_BLACK = (12, 12, 18)
COLOR_WHITE = (248, 248, 244)
COLOR_SKY_DEFAULT = (96, 168, 212)
COLOR_GROUND_DEFAULT = (78, 128, 62)
COLOR_LANE_LINE = (112, 164, 86)
COLOR_DORA_DEFAULT = (232, 84, 134)
COLOR_FOX_DEFAULT = (214, 92, 34)
COLOR_OBS_DEFAULT = (122, 82, 48)
COLOR_DANGER_LOW = (72, 200, 96)
COLOR_DANGER_MID = (240, 204, 56)
COLOR_DANGER_HIGH = (230, 56, 56)
COLOR_UI_BG = (20, 24, 38)
COLOR_UI_BORDER = (220, 224, 240)
COLOR_UI_ACCENT = (250, 208, 72)

# Power-ups
POWERUP_SPAWN_INTERVAL = 12.0
POWERUP_FIRST_SPAWN_DELAY = 5.0
POWERUP_TYPES = ("speed_boost", "shield", "skateboard", "coin_magnet", "fox_repellent", "double_coins")
POWERUP_DEFS = {
    "speed_boost": {
        "label": "Speed Boost",
        "duration": 6.0,
        "color": (246, 226, 62),
        "sound": "powerup_whoosh",
    },
    "shield": {
        "label": "Shield",
        "duration": 15.0,
        "color": (72, 224, 240),
        "sound": "powerup_chime",
    },
    "skateboard": {
        "label": "Skateboard",
        "duration": 12.0,
        "color": (64, 224, 168),
        "sound": "powerup_whoosh",
    },
    "coin_magnet": {
        "label": "Coin Magnet",
        "duration": 8.0,
        "color": (228, 86, 220),
        "sound": "powerup_hum",
    },
    "fox_repellent": {
        "label": "Fox Repellent",
        "duration": 5.0,
        "color": (82, 222, 108),
        "sound": "powerup_burst",
    },
    "double_coins": {
        "label": "Double Coins",
        "duration": 10.0,
        "color": (248, 192, 46),
        "sound": "powerup_ding",
    },
}

# Asset directories ensured optionally
ASSET_SUBDIRS = (
    "characters",
    "skins",
    "fox",
    "backgrounds/jungle",
    "backgrounds/plains",
    "backgrounds/cherry",
    "backgrounds/desert",
    "backgrounds/swamp",
    "backgrounds/taiga",
    "backgrounds/badlands",
    "backgrounds/savanna",
    "backgrounds/village",
    "backgrounds/nether",
    "backgrounds/lush_caves",
    "backgrounds/midnight",
    "backgrounds/ice_spikes",
    "backgrounds/the_end",
    "obstacles",
    "collectibles",
    "powerups",
    "sounds",
    "music",
    "fonts",
)


def ensure_directories() -> None:
    """Ensure data and optional asset folders exist without failing."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for sub in ASSET_SUBDIRS:
        os.makedirs(ASSETS_DIR / sub, exist_ok=True)
