"""Hand-authored palette-index pixel art grids for Dora, Fox, items, and obstacles."""
from __future__ import annotations

from typing import Dict, List, Tuple

import pygame

Palette = Dict[str, Tuple[int, int, int, int]]

# Shared retro 16-color character palettes
DORA_PALETTE: Palette = {
    ".": (0, 0, 0, 0),
    "K": (20, 14, 24, 255),      # Outline
    "H": (78, 42, 26, 255),      # Hair brown
    "h": (118, 68, 38, 255),     # Hair highlight
    "S": (244, 198, 158, 255),   # Skin
    "s": (214, 160, 122, 255),   # Skin shade
    "P": (236, 86, 146, 255),    # Pink shirt
    "p": (184, 52, 108, 255),    # Shirt shade
    "O": (248, 148, 52, 255),    # Shorts orange
    "B": (146, 84, 212, 255),    # Backpack purple
    "W": (248, 248, 244, 255),   # Socks / eye highlight
    "R": (222, 54, 64, 255),     # Shoe / ribbon red
}

FOX_PALETTE: Palette = {
    ".": (0, 0, 0, 0),
    "K": (24, 12, 14, 255),      # Outline
    "F": (226, 98, 32, 255),     # Fur orange
    "f": (172, 62, 22, 255),     # Fur dark
    "C": (248, 232, 196, 255),   # Cream chest/tail tip
    "E": (248, 224, 64, 255),    # Glowing eye
    "R": (228, 48, 56, 255),     # Angry eye / tongue
    "W": (250, 250, 250, 255),   # Fang white
    "N": (20, 16, 24, 255),      # Nose / paws
}


def render_grid(grid: List[str], palette: Palette, scale: int = 1) -> pygame.Surface:
    """Convert a character-grid sprite into a crisp nearest-neighbor RGBA Surface."""
    h = len(grid)
    w = max(len(row) for row in grid) if h else 1
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col and col[3] > 0:
                surf.set_at((x, y), col)
    if scale > 1:
        surf = pygame.transform.scale(surf, (w * scale, h * scale))
    return surf


# --- Dora (16x22 logical grid) ---
_DORA_HEAD = [
    ".....KKKKKK.....",
    "....KhhhhhhK....",
    "...KHHHhhHHHK...",
    "...KHHSSSHHHK...",
    "...KHSSWKSHHK...",
    "...KHSSSSSSHK...",
    "...KHHsSSSHHK...",
    "....KKPPPPKK....",
]

DORA_RUN_FRAMES: List[List[str]] = [
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "....KOOKKOOK....",
        "...KSSK..KSSK...",
        "...KWWK..KWWK...",
        "..KRRRK..KRRRK..",
        "..KKKKK..KKKKK..",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "..KBBpPPPPpK....",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "....KOOK.KOOK...",
        "....KSSK.KSSK...",
        "....KWWK..KWWK..",
        "...KRRRK..KRRRK.",
        "...KKKKK..KKKKK.",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        ".....KOOOOK.....",
        ".....KSSSSK.....",
        ".....KWWWWK.....",
        "....KRRRRRK.....",
        "....KKKKKKK.....",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "...KBBpPPPPpK...",
        "..KBBPPPPPPPK...",
        "....KOOOOOOK....",
        "...KOOK..KOOK...",
        "..KSSK...KSSK...",
        "..KWWK....KWWK..",
        ".KRRRK....KRRRK.",
        ".KKKKK....KKKKK.",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "....KOOK.KOOK...",
        "...KSSK...KSSK..",
        "...KWWK...KWWK..",
        "..KRRRK...KRRRK.",
        "..KKKKK...KKKKK.",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPK...",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        ".....KOOKOOK....",
        "....KSSKKSSK....",
        "....KWWKKWWK....",
        "...KRRRKKRRRK...",
        "...KKKKKKKKKK...",
        "................",
    ],
]

DORA_JUMP_FRAMES: List[List[str]] = [
    _DORA_HEAD + [
        "..KKBBPPPPPPKK..",
        "..KBBpPPPPpPPK..",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "...KOOK..KOOK...",
        "..KSSK...KSSK...",
        "..KWWK...KWWK...",
        "..KRRK...KRRK...",
        "..KKKK...KKKK...",
        "................",
    ],
    _DORA_HEAD + [
        "...KBBPPPPPPKK..",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "...KOOK.KOOK....",
        "...KSSK.KWWK....",
        "..KWWK..KRRK....",
        "..KRRK..KKKK....",
        "..KKKK..........",
        "................",
    ],
]

DORA_FALL_FRAMES: List[List[str]] = [
    _DORA_HEAD + [
        "..K.BBPPPPPP.K..",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "...KOOK..KOOK...",
        "...KSSK..KSSK...",
        "...KWWK..KWWK...",
        "..KRRRK..KRRRK..",
        "..KKKKK..KKKKK..",
        "................",
    ],
]

DORA_SLIDE_FRAMES: List[List[str]] = [
    [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....KKKKKK......",
        "...KhhhhhhK.....",
        "..KHHSSSHHHK....",
        "..KHSSWKSHHK....",
        ".KBBPPPPPSSK....",
        ".KBBpPPPPPPK....",
        "..KOOOOOOOOSSKK.",
        "..KOOOOOOOWWRRK.",
        "...KKKKKKKKKKKK.",
        "................",
    ],
]

DORA_HIT_FRAMES: List[List[str]] = [
    _DORA_HEAD + [
        "..KBBPPPPPPPK...",
        "..KBBpPPRRpPK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "...KOOK..KOOK...",
        "..KSSK...KSSK...",
        "..KWWK...KWWK...",
        "..KRRK...KRRK...",
        "..KKKK...KKKK...",
        "................",
    ],
    [
        ".....KKKKKK.....",
        "....KWWWWWWK....",
        "...KWWWssWWWK...",
        "...KWWSSSWWWK...",
        "...KWSSWKSHWK...",
        "...KWSSSSSSWK...",
        "....KKWWWWKK....",
        "...KWWPPPPWWK...",
        "...KBBpPPPPpK...",
        "...KBBPPPPPPK...",
        "....KOOOOOOK....",
        "....KOOKKOOK....",
        "...KSSK..KSSK...",
        "...KWWK..KWWK...",
        "..KRRRK..KRRRK..",
        "..KKKKK..KKKKK..",
        "................",
        "................",
    ],
]

DORA_LAND_FRAMES: List[List[str]] = [
    [
        "................",
        "................",
        ".....KKKKKK.....",
        "....KhhhhhhK....",
        "...KHHHhhHHHK...",
        "...KHHSSSHHHK...",
        "...KHSSWKSHHK...",
        "...KHSSSSSSHK...",
        "....KKPPPPKK....",
        "..KBBPPPPPPPKK..",
        "..KBBpPPPPpPPK..",
        "...KOOOOOOOOK...",
        "...KOOK..KOOK...",
        "...KWWK..KWWK...",
        "..KRRRK..KRRRK..",
        "..KKKKK..KKKKK..",
        "................",
        "................",
    ],
    DORA_RUN_FRAMES[2],
]

# --- Fox (24x16 logical grid) ---
FOX_RUN_FRAMES: List[List[str]] = [
    [
        ".................K..K...",
        "................KFK.KFK.",
        "................KFFFFFFK",
        "..KKK...........KFFFEFFK",
        ".KCCFK...KKKKKK.KFFFFFFN",
        "KCCfFFKKKFFFFFFFKFFCCFFK",
        "KFFFFFFFFFFFFFFFFFCCCK..",
        ".KffFFFFFFFFFFFFfCCK....",
        "...KFFKKFFFFFFKKFFK.....",
        "..KFFK..KKKKKK..KFFK....",
        ".KNNK............KNNK...",
        ".KKK..............KKK...",
    ],
    [
        ".................K..K...",
        "................KFK.KFK.",
        "....KK..........KFFFFFFK",
        "..KCCFK..KKKKKK.KFFFEFFK",
        ".KCCfFFKKFFFFFFFKFFFFFFN",
        "KFFFFFFFFFFFFFFFFFFCCFFK",
        ".KffFFFFFFFFFFFFfCCCK...",
        "..KFFFFFFFFFFFFfCCK.....",
        "....KFFK.KKKKK.KFFK.....",
        "....KNNK......KFFK......",
        "....KKK.......KNNK......",
        "..............KKK.......",
    ],
    [
        ".................K..K...",
        "................KFK.KFK.",
        "................KFFFFFFK",
        ".KKK............KFFFEFFK",
        "KCCFK...KKKKKK..KFFFFFFN",
        "KCCfFFKKFFFFFFFFKFFCCFFK",
        ".KFFFFFFFFFFFFFFFFCCCK..",
        "..KffFFFFFFFFFFFfCCK....",
        ".....KFFKKKKKKFFK.......",
        "....KFFK.....KFFK.......",
        "....KNNK.....KNNK.......",
        "....KKK......KKK........",
    ],
    [
        ".................K..K...",
        "................KFK.KFK.",
        "...KK...........KFFFFFFK",
        ".KCCFK...KKKKKK.KFFFEFFK",
        "KCCfFFKKKFFFFFFFKFFFFFFN",
        "KFFFFFFFFFFFFFFFFFFCCFFK",
        ".KffFFFFFFFFFFFFfCCCK...",
        "..KFFK.FFFFFFFFfCCK.....",
        "..KNNK..KKKKKK..KFFK....",
        "..KKK...........KNNK....",
        "................KKK.....",
        "........................",
    ],
]

FOX_SNARL_FRAMES: List[List[str]] = [
    [
        ".................K..K...",
        "................KFK.KFK.",
        ".KKK............KFFFFFFK",
        "KCCFK...KKKKKK..KFFFRFFK",
        "KCCfFFKKFFFFFFFFKFFFFWFN",
        ".KFFFFFFFFFFFFFFFFWWWRWK",
        "..KffFFFFFFFFFFFfCCCK...",
        "...KFFKKFFFFFFKKFFK.....",
        "..KFFK..KKKKKK..KFFK....",
        ".KNNK............KNNK...",
        ".KKK..............KKK...",
        "........................",
    ],
    [
        ".................K..K...",
        "................KFK.KFK.",
        ".KKK....KKKKKK..KFFFFFFK",
        "KCCFK.KKFFFFFFFFKFFFRFFK",
        "KCCfFKFFFFFFFFFFFFWWWFFN",
        ".KFFFFFFFFFFFFFFFWWWRRWN",
        "..KffFFFFFFFFFFFfCCCK...",
        "...KFFKKFFFFFFKKFFK.....",
        "...KFFK..KKKK..KFFK.....",
        "...KNNK........KNNK.....",
        "...KKK..........KKK.....",
        "........................",
    ],
]

FOX_LUNGE_FRAMES: List[List[str]] = [
    [
        ".................K..K...",
        "................KFK.KFK.",
        "...KK...KKKKKK..KFFFFFFK",
        ".KCCFK.KFFFFFFFFKFFFRFFK",
        "KCCfFFKFFFFFFFFFFFWWWWWN",
        ".KFFFFFFFFFFFFFFFWRRRRRK",
        "..KffFFFFFFFFFFFFCCCK...",
        "...KFFK..KKKK...KFFK....",
        "..KFFK...........KFFK...",
        ".KNNK.............KNNK..",
        ".KKK..............KKK...",
        "........................",
    ],
    [
        "................K..K....",
        "...............KFK.KFK..",
        "..KK...KKKKKK..KFFFFFFK.",
        "KCCFK.KFFFFFFFFKFFFRFFK.",
        "KCCfFKFFFFFFFFFFFFWWWWWN",
        ".KFFFFFFFFFFFFFFFWRRRRRK",
        "..KffFFFFFFFFFFFfCCCK...",
        "..KFFK...KKKK...KFFK....",
        ".KNNK............KNNK...",
        ".KKK..............KKK...",
        "........................",
        "........................",
    ],
]

FOX_HOP_FRAMES: List[List[str]] = [
    FOX_RUN_FRAMES[0],
    FOX_RUN_FRAMES[2],
]


# --- Obstacle pixel grids ---
OBSTACLE_GRIDS: Dict[str, Tuple[List[str], Palette]] = {
    "log": (
        [
            "..KKKKKKKKKKKKKK..",
            ".KBBBBBBbbBBBBBBK.",
            "KBBCCBBbBBbBBBBbBK",
            "KBCccBBBBBBbBBBBbK",
            "KBBCCBbBBbBBBBbBBK",
            ".KbbbbbbbbbbbbbbK.",
            "..KKKKKKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (26, 16, 12, 255),
            "B": (128, 78, 38, 255),
            "b": (88, 52, 24, 255),
            "C": (184, 134, 78, 255),
            "c": (146, 98, 52, 255),
        },
    ),
    "rock": (
        [
            "....KKKKKKKK....",
            "..KKGGGGGGGGKK..",
            ".KGGLLGGGGGGggK.",
            "KGGLLGGGGGGggGGK",
            "KGGGGGGggGGGGggK",
            "KggGGggggggggggK",
            ".KKKKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (24, 26, 30, 255),
            "G": (124, 130, 138, 255),
            "g": (82, 86, 94, 255),
            "L": (168, 174, 182, 255),
        },
    ),
    "branch": (
        [
            "KKKKKKKKKKKKKKKKKKKKKK",
            "KBBBBbbBBBBbbBBBBbbBBK",
            "KKLKKLLKbbKKKKLLKLLKKK",
            ".KLLLLLKK.K..KLLLLLLK.",
            "..KllKK......KKllLLK..",
            "...KK..........KKKK...",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (20, 24, 16, 255),
            "B": (112, 70, 34, 255),
            "b": (76, 46, 22, 255),
            "L": (64, 152, 58, 255),
            "l": (38, 98, 38, 255),
        },
    ),
    "fence": (
        [
            ".KK...KK...KK...KK.",
            "KWWK.KWWK.KWWK.KWWK",
            "KWWKKKWWKKKWWKKKWWK",
            "KwwwwwWWwwwwWWwwwwK",
            "KWWK.KWWK.KWWK.KWWK",
            "KwwwwwWWwwwwWWwwwwK",
            "KWWK.KWWK.KWWK.KWWK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (32, 20, 12, 255),
            "W": (184, 128, 66, 255),
            "w": (132, 86, 40, 255),
        },
    ),
    "haystack": (
        [
            "....KKKKKKKK....",
            "..KKYYYYYYYYKK..",
            ".KYYyYYYYYYyYYK.",
            "KYYYYyYYYYyYYYYK",
            "KYyYYYYYYYYYYyYK",
            "KyyyyYYYYYYyyyyK",
            ".KKKKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (48, 32, 12, 255),
            "Y": (236, 194, 62, 255),
            "y": (184, 138, 34, 255),
        },
    ),
    "cart": (
        [
            ".KKKKKKKKKKKKKKKK.",
            "KWWWWwwwwWWWWwwwwK",
            "KWwwWWwwWWwwWWwwWK",
            "KKKKKKKKKKKKKKKKKK",
            "..KRRK......KRRK..",
            "..KKKK......KKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (26, 18, 12, 255),
            "W": (162, 98, 52, 255),
            "w": (118, 66, 32, 255),
            "R": (88, 56, 34, 255),
        },
    ),
    "root": (
        [
            ".....KKKKKK.....",
            "..KKKBBBBBBKK...",
            ".KBBbbBBBBbbBK..",
            "KBBbBBBBBBBBbbK.",
            "KbbbBKKKKBBbbbKK",
            "KKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (28, 16, 22, 255),
            "B": (132, 76, 84, 255),
            "b": (88, 46, 54, 255),
        },
    ),
    "floating_platform": (
        [
            ".KKKKKKKKKKKKKKKKKKKK.",
            "KPPPPppppPPPPppppPPPPK",
            "KPPppPPPPppPPppppPPPPK",
            ".KKKKKKKKKKKKKKKKKKKK.",
            "...KPPK........KPPK...",
            "....KK..........KK....",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (46, 20, 38, 255),
            "P": (244, 152, 188, 255),
            "p": (196, 102, 144, 255),
        },
    ),
    "water_pit": (
        [
            "BBBBBBBBBBBBBBBBBBBBBB",
            "BCCCBBCCBBBBCCBBCCCBBB",
            "bBBBBBBbBBBBBBbBBBBBBb",
            "bbbbbbbbbbbbbbbbbbbbbb",
        ],
        {
            ".": (0, 0, 0, 0),
            "B": (42, 118, 162, 255),
            "b": (24, 72, 108, 255),
            "C": (132, 204, 224, 255),
        },
    ),
    "poison_plant": (
        [
            "....KK..KK..KK..",
            "...KPPKKPPKKPPK.",
            "..KPPgPPPPgPPPK.",
            "...KKGGGGGGKK...",
            ".....KGGGGK.....",
            "...KKGGggGGKK...",
            "..KGGgGGGGgGGK..",
            "...KKKKKKKKKK...",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (16, 28, 16, 255),
            "G": (92, 198, 66, 255),
            "g": (54, 134, 42, 255),
            "P": (204, 72, 186, 255),
        },
    ),
    "broken_bridge": (
        [
            "KKKKKKKKKKKKKKKK",
            "KWWWwwK..KwwWWWK",
            "KwwwWWK..KWWwwwK",
            "KWWK..K..K..KWWK",
            "KKKK........KKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (28, 20, 14, 255),
            "W": (134, 96, 62, 255),
            "w": (88, 62, 38, 255),
        },
    ),
    "barrel": (
        [
            "..KKKKKKKKKK..",
            ".KBBBBBBBBBBK.",
            "KGGGGGGGGGGGGK",
            "KBBbBBbBBbBBBK",
            "KBBbBBbBBbBBBK",
            "KGGGGGGGGGGGGK",
            ".KbbbbbbbbbbK.",
            "..KKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (24, 16, 12, 255),
            "B": (148, 88, 44, 255),
            "b": (104, 58, 28, 255),
            "G": (118, 124, 134, 255),
        },
    ),
    "crate": (
        [
            "KKKKKKKKKKKKKK",
            "KWWwwwwwwwwWWK",
            "KWwWWwwwwWWwWK",
            "KWwwWWwwWWwwWK",
            "KWwwwWWWWwwwWK",
            "KWwwWWwwWWwwWK",
            "KWWwwwwwwwwWWK",
            "KKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (28, 18, 12, 255),
            "W": (182, 132, 74, 255),
            "w": (132, 88, 46, 255),
        },
    ),
    "fallen_branch": (
        [
            "KKKKKKKKKKKKKKKKKK",
            "KPPPppPPPPppPPPPpK",
            "KPpPGGGPPPpGGGPpPK",
            ".KpppppPPPPppppK..",
            "..KKKKKKKKKKKKK...",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (12, 14, 26, 255),
            "P": (78, 66, 108, 255),
            "p": (48, 40, 72, 255),
            "G": (128, 224, 146, 255),
        },
    ),
    "shadow": (
        [
            "..KKKKKKKKKKKKKKKK..",
            ".KDDDdDDDDDDdDDDDDK.",
            "KDDdDDEEDDDDEEDDDdDK",
            "KDDDDDDDDDDDDDDDDDDK",
            ".KKdDDDKKDDKKDDDdKK.",
            "..KK..KK....KK..KK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (8, 6, 18, 255),
            "D": (34, 24, 68, 255),
            "d": (58, 42, 108, 255),
            "E": (224, 88, 198, 255),
        },
    ),
}


def build_dora_animations(scale: int = 1) -> Dict[str, List[pygame.Surface]]:
    return {
        "RUN": [render_grid(f, DORA_PALETTE, scale) for f in DORA_RUN_FRAMES],
        "JUMP": [render_grid(f, DORA_PALETTE, scale) for f in DORA_JUMP_FRAMES],
        "SLIDE": [render_grid(f, DORA_PALETTE, scale) for f in DORA_SLIDE_FRAMES],
        "FALL": [render_grid(f, DORA_PALETTE, scale) for f in DORA_FALL_FRAMES],
        "HIT": [render_grid(f, DORA_PALETTE, scale) for f in DORA_HIT_FRAMES],
        "LAND": [render_grid(f, DORA_PALETTE, scale) for f in DORA_LAND_FRAMES],
    }


def build_fox_animations(scale: int = 1) -> Dict[str, List[pygame.Surface]]:
    return {
        "run": [render_grid(f, FOX_PALETTE, scale) for f in FOX_RUN_FRAMES],
        "snarl": [render_grid(f, FOX_PALETTE, scale) for f in FOX_SNARL_FRAMES],
        "lunge": [render_grid(f, FOX_PALETTE, scale) for f in FOX_LUNGE_FRAMES],
        "hop": [render_grid(f, FOX_PALETTE, scale) for f in FOX_HOP_FRAMES],
    }
