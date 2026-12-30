"""Hand-authored palette-index pixel art grids for Dora, Fox, items, and obstacles."""
from __future__ import annotations

from typing import Dict, List, Tuple

import pygame

Palette = Dict[str, Tuple[int, int, int, int]]

# Shared retro character palettes (backward-compatible keys + richer highlights/shades)
DORA_PALETTE: Palette = {
    ".": (0, 0, 0, 0),
    "K": (22, 14, 24, 255),      # Outline
    "H": (82, 44, 26, 255),      # Hair brown
    "h": (136, 78, 42, 255),     # Hair highlight
    "d": (52, 26, 16, 255),      # Hair deep shadow
    "S": (246, 200, 160, 255),   # Skin
    "s": (216, 162, 122, 255),   # Skin shade
    "c": (242, 142, 144, 255),   # Cheek blush
    "P": (238, 86, 148, 255),    # Pink shirt
    "p": (186, 52, 108, 255),    # Shirt shade
    "l": (252, 140, 186, 255),   # Shirt highlight
    "O": (248, 148, 48, 255),    # Shorts orange
    "o": (204, 106, 26, 255),    # Shorts shade
    "B": (148, 82, 214, 255),    # Backpack purple
    "b": (102, 48, 160, 255),    # Backpack shade
    "L": (188, 128, 242, 255),   # Backpack flap light
    "Y": (248, 214, 72, 255),    # Map / buckle gold
    "W": (250, 250, 246, 255),   # Socks / eye highlight / sole
    "E": (42, 24, 18, 255),      # Eye iris
    "R": (226, 52, 66, 255),     # Shoe red
    "r": (168, 30, 44, 255),     # Shoe shade
}

FOX_PALETTE: Palette = {
    ".": (0, 0, 0, 0),
    "K": (22, 12, 16, 255),      # Outline
    "F": (230, 100, 32, 255),    # Fur orange
    "f": (172, 60, 20, 255),     # Fur dark / dorsal stripe
    "a": (248, 148, 56, 255),    # Fur amber highlight
    "C": (250, 236, 202, 255),   # Cream chest/tail tip/inner ear
    "c": (220, 194, 152, 255),   # Cream shade
    "E": (252, 224, 62, 255),    # Glowing amber eye
    "R": (234, 48, 58, 255),     # Angry crimson eye / tongue
    "W": (252, 252, 252, 255),   # Fang white
    "N": (26, 20, 28, 255),      # Nose / dark stockings
    "n": (54, 42, 54, 255),      # Stocking highlight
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


# --- Dora (18x22 refined retro pixel grid) ---
_DORA_HEAD = [
    "......KKKKKK......",
    "....KKhhHHHKKK....",
    "...KhhHHHHHHHKK...",
    "...KHHHhhHHHHHK...",
    "..KdHSSSSHhSSHHK..",
    "..KdHSSSWESSSHHK..",
    "..KdHSScEEEEsHHK..",
    "...KdHsSSSSSSHK...",
    "....KKddSSsKKK....",
]

_DORA_HEAD_BOB = [
    "......KKKKKK......",
    ".....KhhHHHKKK....",
    "....KhhHHHHHHHKK..",
    "...KHHHhhHHHHHK...",
    "...KdHSSSSHhSSHHK.",
    "...KdHSSSWESSSHHK.",
    "..KddHSScEEEEsHHK.",
    "..KddHsSSSSSSHK...",
    "....KKddSSsKKK....",
]

DORA_RUN_FRAMES: List[List[str]] = [
    # Frame 0: Wide right stride
    _DORA_HEAD + [
        "..KYLBPlPPPPPpK...",
        "..KBBBPpPPPPPSSK..",
        "..KbBYPPLPPPPpSK..",
        "...KKBOOOOOOOKK...",
        "....KOooKOoooK....",
        "...KSSK...KSSK....",
        "...KWWK...KWWK....",
        "..KRRrK...KRRRK...",
        "..KWWWK...KWWWK...",
        "..KKKKK...KKKKK...",
    ],
    # Frame 1: Passing high
    _DORA_HEAD_BOB + [
        "..KYLBPlPPPPPPK...",
        "..KBBBPpPPPPPpSK..",
        "..KbBYPPPPPPpSK...",
        "...KKBOOOOOOOKK...",
        "....KOooK.KooK....",
        "....KSSK..KSSK....",
        "....KWWK...KWWK...",
        "...KRRRK...KRRrK..",
        "...KWWWK...KWWWK..",
        "...KKKKK...KKKKK..",
    ],
    # Frame 2: Mid contact tuck
    _DORA_HEAD + [
        "..KYLBPlPPPPPPK...",
        "..KBBBPpPPPPPPK...",
        "..KbBYPPLPPSSKK...",
        "...KKBOOOOOOOKK...",
        ".....KOoKOooK.....",
        ".....KSSKKSSK.....",
        ".....KWWKKWWK.....",
        "....KRRRKKRRrK....",
        "....KWWWKKWWWK....",
        "....KKKKKKKKKK....",
    ],
    # Frame 3: Wide left stride
    _DORA_HEAD_BOB + [
        "..KYLBPlPPPPPSKK..",
        "..KBBBPpPPPPPSSK..",
        "..KbBYPPLPPPPpK...",
        "...KKBOOOOOOOKK...",
        "...KOooK..KoooK...",
        "..KSSK.....KSSK...",
        "..KWWK.....KWWK...",
        ".KRRrK.....KRRRK..",
        ".KWWWK.....KWWWK..",
        ".KKKKK.....KKKKK..",
    ],
    # Frame 4: Push off
    _DORA_HEAD + [
        "..KYLBPlPPPPPpK...",
        "..KBBBPpPPPPPPK...",
        "..KbBYPPLPPPSSK...",
        "...KKBOOOOOOOKK...",
        "....KooK..KooK....",
        "...KSSK...KSSK....",
        "...KWWK...KWWK....",
        "..KRRRK...KRRrK...",
        "..KWWWK...KWWWK..",
        "..KKKKK...KKKKK...",
    ],
    # Frame 5: Recovery gather
    _DORA_HEAD_BOB + [
        "..KYLBPlPPPPPPK...",
        "..KBBBPpPPPPPpK...",
        "..KbBYPPLPPPpSK...",
        "...KKBOOOOOOOKK...",
        ".....KOooKOoK.....",
        "....KSSK..KSSK....",
        "....KWWK..KWWK....",
        "...KRRrK..KRRRK...",
        "...KWWWK..KWWWK...",
        "...KKKKK..KKKKK...",
    ],
]

DORA_JUMP_FRAMES: List[List[str]] = [
    # Launch
    _DORA_HEAD + [
        "..KYLBPlPPPPSSKK..",
        "..KBBBPpPPPPPpK...",
        "..KbBYPPPPPPpK....",
        "...KKBOOOOOOOKK...",
        "...KOooK..KooK....",
        "..KSSK....KWWK....",
        "..KWWK....KRRrK...",
        "..KRRRK...KWWWK...",
        "..KWWWK...KKKKK...",
        "..KKKKK...........",
    ],
    # Apex tuck
    _DORA_HEAD_BOB + [
        ".KSKYLBPlPPPPSSK..",
        "..KBBBPpPPPPPPK...",
        "..KbBYPPLPPPPpK...",
        "...KKBOOOOOOOKK...",
        "....KOooKOoooK....",
        "...KSSK..KWWWK....",
        "...KWWK..KRRRK....",
        "...KRRrK.KKKKK....",
        "...KKKKK..........",
        "..................",
    ],
]

DORA_FALL_FRAMES: List[List[str]] = [
    _DORA_HEAD_BOB + [
        ".KSKYLBPlPPPPSSK..",
        "..KBBBPpPPPPPPK...",
        "..KbBYPPPPPPPpK...",
        "...KKBOOOOOOOKK...",
        "...KooK...KoooK...",
        "..KSSK.....KSSK...",
        "..KWWK.....KWWK...",
        "..KRRrK...KRRRK...",
        "..KWWWK...KWWWK...",
        "..KKKKK...KKKKK...",
    ],
]

DORA_SLIDE_FRAMES: List[List[str]] = [
    [
        "..................",
        "..................",
        "..................",
        "..................",
        "..................",
        "....KKKKKK........",
        "..KKhhHHHKKK......",
        ".KddHSSSSHhKK.....",
        ".KdHSSSWESSSHK....",
        "KYLHSScEEEEsK.....",
        "KBBBPPlPPPPPPKK...",
        "KbBYPPPPPPPPSSK...",
        ".KKKOOOOOOoSSKWWK.",
        "..KKoooooooWWRRRK.",
        "...KKKKKKKKKKKKKK.",
        "..................",
    ],
]

DORA_HIT_FRAMES: List[List[str]] = [
    _DORA_HEAD + [
        "..KYLBPlPPPPPPK...",
        ".KSKBBPpPPPRRpSK..",
        "..KbBYPPPPPPPPK...",
        "...KKBOOOOOOOKK...",
        "...KOooK..KooK....",
        "..KSSK....KSSK....",
        "..KWWK....KWWK....",
        "..KRRrK...KRRRK...",
        "..KWWWK...KWWWK...",
        "..KKKKK...KKKKK...",
    ],
    [
        "......KKKKKK......",
        "....KKWWWWWWKK....",
        "...KWWWhhWWWWWK...",
        "...KWWWssWWWWWK...",
        "..KWWSSSWESWWWK...",
        "..KWWSScEEEWWWK...",
        "...KWWSSSSSSWWK...",
        "....KKWWWWWWKK....",
        "..KYLWWPPPPWWKK...",
        "..KBBBPpPPPPSSK...",
        "..KbBYPPPPPPpSK...",
        "...KKBOOOOOOOKK...",
        "....KOooKOoooK....",
        "...KSSK...KSSK....",
        "...KWWK...KWWK....",
        "..KRRrK...KRRRK...",
        "..KWWWK...KWWWK...",
        "..KKKKK...KKKKK...",
        "..................",
    ],
]

DORA_LAND_FRAMES: List[List[str]] = [
    [
        "..................",
        "......KKKKKK......",
        "....KKhhHHHKKK....",
        "...KhhHHHHHHHKK...",
        "...KHHHhhHHHHHK...",
        "..KdHSSSSHhSSHHK..",
        "..KdHSSSWESSSHHK..",
        "..KdHSScEEEEsHHK..",
        "...KdHsSSSSSSHK...",
        "....KKddSSsKKK....",
        ".KSKYLBPlPPPSSKK..",
        "..KBBBPpPPPPPpK...",
        "..KbBYPPLPPPPpK...",
        "...KKBOOOOOOOKK...",
        "...KooK...KooK....",
        "...KWWK...KWWK....",
        "..KRRrK...KRRRK...",
        "..KWWWK...KWWWK...",
        "..KKKKK...KKKKK...",
    ],
    DORA_RUN_FRAMES[2],
]

# --- Fox (28x15 refined retro pixel grid) ---
FOX_RUN_FRAMES: List[List[str]] = [
    # Frame 0: Extended gallop
    [
        "....................KK..KK..",
        "...................KFCKKFCK.",
        "...................KFFaaFFK.",
        ".KKKK..............KFFfFFfK.",
        "KCCCaKK.....KKKKKK.KFFaEFFK.",
        "KCCcFFaKK.KKFaaaaFKKFFFFFfKN",
        ".KFFaaFFFKKFFFFFFFFFFFFCCCK.",
        "..KfffFFFFFFFFFFFFFFfCCCCK..",
        "....KKKKKFFFFFFFFFFffCCCK...",
        "....KFFfK.KKKKKKKKKK.KFFK...",
        "...KFFK..............KFFK...",
        "..KNNK................KNNK..",
        "..KnNK................KnNK..",
        "..KKK..................KKK..",
        "............................",
    ],
    # Frame 1: Gathered spring
    [
        "....................KK..KK..",
        "...................KFCKKFCK.",
        "...KKK.............KFFaaFFK.",
        ".KCCCaK.....KKKKKK.KFFfFFfK.",
        "KCCcFFaKKKKKFaaaaFKKFFaEFFK.",
        ".KFFaaFFFFFFFFFFFFFFFFFFFfKN",
        "..KfffFFFFFFFFFFFFFFFCCCK...",
        "...KFFfFFFFFFFFFFFFfCCCK....",
        ".....KFFK.KKKKKKK.KFFfK.....",
        ".....KFFK.........KFFK......",
        ".....KNNK........KNNK.......",
        ".....KnNK........KnNK.......",
        ".....KKK.........KKK........",
        "............................",
        "............................",
    ],
    # Frame 2: Airborne stretch
    [
        "....................KK..KK..",
        "...................KFCKKFCK.",
        "...................KFFaaFFK.",
        "..KKKK.............KFFfFFfK.",
        ".KCCCaKK...KKKKKKK.KFFaEFFK.",
        "KCCcFFaKKKKFFaaaaFKKFFFFFfKN",
        "KFFFaaFFFFFFFFFFFFFFFFCCCK..",
        ".KffffFFFFFFFFFFFFFFfCCCCK..",
        "...KKKFFKKFFFFFFFFKKffCCK...",
        "..KFFfK...KKKKKKKK...KFFK...",
        "..KNNK................KNNK..",
        "..KnNK................KnNK..",
        "..KKK..................KKK..",
        "............................",
        "............................",
    ],
    # Frame 3: Push forward
    [
        "....................KK..KK..",
        "...................KFCKKFCK.",
        "....KK.............KFFaaFFK.",
        "..KCCaK....KKKKKKK.KFFfFFfK.",
        ".KCCcFFaKKKFFaaaaFKKFFaEFFK.",
        "KFFaaFFFFFFFFFFFFFFFFFFFFfKN",
        ".KfffFFFFFFFFFFFFFFfCCCCK...",
        "..KFFfK.FFFFFFFFFFffCCCK....",
        "..KNNK...KKKKKKKK..KFFK.....",
        "..KnNK.............KNNK.....",
        "..KKK..............KnNK.....",
        "...................KKK......",
        "............................",
        "............................",
        "............................",
    ],
]

FOX_SNARL_FRAMES: List[List[str]] = [
    # Ears pinned back, fangs bared, glowing red eye
    [
        "............................",
        ".................KK..KK.....",
        ".KKKK...........KFCKKFCKK...",
        "KCCCaKK...KKKKKKKFFaaFFFFK..",
        "KCCcFFaKKKFaaaaFFFFFfRRFFK..",
        ".KFFaaFFFFFFFFFFFFFFFFFFWfN.",
        "..KfffFFFFFFFFFFFFfCCWWWWWN.",
        "...KFFfK.FFFFFFFFfCCCWRRRWK.",
        "...KFFK..KKKKKKKK..KFFKKKK..",
        "..KNNK.............KFFK.....",
        "..KnNK.............KNNK.....",
        "..KKK..............KKK......",
        "............................",
        "............................",
        "............................",
    ],
    [
        "............................",
        "................KK..KK......",
        ".KKKK..........KFCKKFCKK....",
        "KCCCaKK..KKKKKKKFFaaFFFFK...",
        "KCCcFFaKKFaaaaFFFFFfRRFFK...",
        ".KFFaaFFFFFFFFFFFFFFFFFFWWWN",
        "..KfffFFFFFFFFFFFFfCCWRRRRN.",
        "...KFFfK.FFFFFFFFfCCCWWWWWK.",
        "....KFFK..KKKKKK...KFFKKKK..",
        "....KNNK...........KFFK.....",
        "....KnNK...........KNNK.....",
        "....KKK............KKK......",
        "............................",
        "............................",
        "............................",
    ],
]

FOX_LUNGE_FRAMES: List[List[str]] = [
    [
        "............................",
        ".................KK..KK.....",
        "..KKKK..........KFCKKFCKK...",
        ".KCCCaK..KKKKKKKFFaaFFFFK...",
        "KCCcFFaKKFaaaaFFFFFfRRFFK...",
        "KFFaaFFFFFFFFFFFFFFFFFFWWWWWN",
        ".KfffFFFFFFFFFFFFfCCWRRRRRRK",
        "..KFFfK..KKKKKK...CCCWWKKKK.",
        "..KFFK.............KFFK.....",
        ".KNNK...............KNNK....",
        ".KnNK...............KnNK....",
        ".KKK................KKK.....",
        "............................",
        "............................",
        "............................",
    ],
    [
        "............................",
        "..................KK..KK....",
        ".KKKK............KFCKKFCKK..",
        "KCCCaKK..KKKKKKKFFaaFFFFK...",
        "KCCcFFaKKFaaaaFFFFFfRRFFK...",
        ".KFFaaFFFFFFFFFFFFFFFFFFWWWWWN",
        "..KfffFFFFFFFFFFFFfCCWRRRRRRK",
        "..KFFfK..KKKKKK...CCCWWKKKK.",
        ".KNNK..............KFFK.....",
        ".KnNK...............KNNK....",
        ".KKK................KnNK....",
        "....................KKK.....",
        "............................",
        "............................",
        "............................",
    ],
]

FOX_HOP_FRAMES: List[List[str]] = [
    FOX_RUN_FRAMES[1],
    FOX_RUN_FRAMES[2],
]


# --- Obstacle pixel grids ---
OBSTACLE_GRIDS: Dict[str, Tuple[List[str], Palette]] = {
    "cactus": (
        [
            ".......KKKYKK.....",
            "......KKGPPPKK....",
            "......KGGlgGGK.KK.",
            ".KK...KGGlgGGKKGGK",
            "KGGK..KGGlgGGKGlGK",
            "KglK..KsGlgGGKGlGK",
            "KglKKKKGGlgGGKGlGK",
            "KGGgGGKGGlgGGKglGK",
            ".KKKKKKGGlgGGKKKK.",
            "......KGGlgGGK....",
            "......KsGlgGGK....",
            "......KGGlgGGK....",
            "......KGGlgGgK....",
            "......KGGlgGGK....",
            ".....KKggggggKK...",
            "....KSSSSSSSSSSK..",
            "....KKKKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (18, 28, 16, 255),
            "G": (56, 148, 68, 255),
            "g": (34, 98, 46, 255),
            "l": (102, 198, 96, 255),
            "s": (246, 240, 204, 255),
            "P": (244, 98, 134, 255),
            "Y": (250, 224, 92, 255),
            "S": (214, 184, 114, 255),
        },
    ),
    "fallen_tree": (
        [
            "..............KK...KKK....",
            ".............KMMKKKMMMK...",
            "..KK.........KbMKbKMMK....",
            ".KbBK...KKKKKKbBKKKKKKK...",
            "KbbBKKKKBMMmBBBBBBbBBCCK..",
            ".KKbBBBBBBBbbBBBBbBBBCcCK.",
            "KbbBBbbBBBBBBBBBBBBbBCcCK.",
            ".KbbBBBBBBBBbbBBBBBBBCcCK.",
            "..KKbBBBBbbbbbbBBbBBBCCK..",
            "...KbbKKKKKKKKKKKKKKKKK...",
            "....KK....................",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (26, 16, 12, 255),
            "B": (126, 78, 38, 255),
            "b": (82, 48, 22, 255),
            "C": (214, 166, 102, 255),
            "c": (152, 104, 52, 255),
            "M": (76, 162, 62, 255),
            "m": (124, 208, 92, 255),
        },
    ),
    "log": (
        [
            "...KKKMMKKKKKKKK..",
            ".KKBBmMMBBBBbBBKK.",
            "KBBbbBBBBbbBBBCcCK",
            "KBBBbbBBBBBBbBCcCK",
            "KbbBBBBbbBBBBBCcCK",
            "KBBBBbbbbBBbBBCCCK",
            ".KKKKKKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (26, 16, 12, 255),
            "B": (132, 80, 38, 255),
            "b": (84, 48, 22, 255),
            "C": (214, 166, 102, 255),
            "c": (150, 102, 52, 255),
            "M": (76, 162, 62, 255),
            "m": (122, 206, 88, 255),
        },
    ),
    "rock": (
        [
            ".....KKKMMKK....",
            "...KKLLLMmGGKK..",
            "..KLLLLGGGGggGK.",
            ".KLLGGGGGGGgggGK",
            "KLLGGGGgGGGGgggK",
            "KGgGGGgggGGggggK",
            "KggggggggggggggK",
            ".KKKKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (24, 26, 30, 255),
            "G": (124, 130, 138, 255),
            "g": (78, 82, 90, 255),
            "L": (176, 184, 194, 255),
            "M": (76, 152, 64, 255),
            "m": (118, 198, 88, 255),
        },
    ),
    "branch": (
        [
            "KKKKKKKKKKKKKKKKKKKKKK",
            "KBBBBbbBBBBbbBBBBbbBBK",
            "KKLKKLLKbbKKKKLLKLLKKK",
            ".KLlLLKK.KV.KLLlLLLLK.",
            "..KllKK...V..KKllLLK..",
            "...KK.....V....KKKK...",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (20, 24, 16, 255),
            "B": (112, 70, 34, 255),
            "b": (76, 46, 22, 255),
            "L": (64, 152, 58, 255),
            "l": (114, 206, 82, 255),
            "V": (44, 118, 42, 255),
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
            "..........KKK..KKKK...",
            "..KK.....KPGGKKGGPK...",
            ".KpPK..KKKPPPPPPPPKK..",
            "KppPKKKPPPPppGGPPPCCK.",
            ".KKpPPPppPPPPPPppPCcCK",
            ".KppPPppPPPPPPppPPCCK.",
            "..KKKKKKKKKKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (12, 14, 26, 255),
            "P": (86, 68, 114, 255),
            "p": (52, 40, 74, 255),
            "G": (128, 236, 152, 255),
            "C": (178, 156, 176, 255),
            "c": (116, 94, 122, 255),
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
    "bamboo_cluster": (
        [
            ".....KKKK........",
            "..KKKKGlK...KK...",
            ".KGlKGglK..KGlK..",
            ".KGlKKKKK..KGlK..",
            ".KggKGlGK..KggK..",
            ".KGlKGglK..KGlK..",
            ".KGlKggGK..KggK..",
            ".KggKGlGK..KGlK..",
            ".KGlKGglK..KGlK..",
            ".KKKKKKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (18, 32, 16, 255),
            "G": (88, 178, 62, 255),
            "l": (152, 224, 96, 255),
            "g": (46, 108, 36, 255),
        },
    ),
    "sandstone_block": (
        [
            "KKKKKKKKKKKKKKKK",
            "KLLLLLLLLLLLLLLK",
            "KSSSSSSSSSSSSSSK",
            "KSSddddddddddSSK",
            "KSSdSSddddSSdSSK",
            "KSSddddddddddSSK",
            "KddddddddddddddK",
            "KKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (64, 46, 22, 255),
            "L": (244, 218, 154, 255),
            "S": (226, 192, 118, 255),
            "d": (176, 134, 68, 255),
        },
    ),
    "snow_drift": (
        [
            "......KKKKKK........",
            "....KKWWWWWWKK......",
            "..KKWWBBBBWWWWKK....",
            ".KWWBBBBBBBBWWWWK...",
            "KWWWWBBBBBBBBBBBBK..",
            "KKKKKKKKKKKKKKKKKK..",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (84, 118, 152, 255),
            "W": (248, 252, 255, 255),
            "B": (184, 214, 238, 255),
        },
    ),
    "ice_spike": (
        [
            "......KK......",
            ".....KWWK.....",
            "....KWCCbK....",
            "...KWWCCbbK...",
            "..KWWCCCbbbK..",
            ".KWWCCCCbbbbK.",
            ".KCCCCCbbbbbbK",
            "KKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (28, 72, 118, 255),
            "W": (224, 248, 255, 255),
            "C": (108, 202, 244, 255),
            "b": (58, 144, 206, 255),
        },
    ),
    "terracotta_pillar": (
        [
            "KKKKKKKKKKKKKKKK",
            "KTTTTTTTTTTTTTTK",
            "KOOOOOOOOOOOOOOK",
            "KYYYYYYYYYYYYYYK",
            "KRRRRRRRRRRRRRRK",
            "KTTTTTTTTTTTTTTK",
            "KOOOOOOOOOOOOOOK",
            "KRRRRRRRRRRRRRRK",
            "KKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (48, 20, 14, 255),
            "T": (186, 88, 54, 255),
            "O": (218, 128, 68, 255),
            "Y": (238, 198, 126, 255),
            "R": (146, 56, 36, 255),
        },
    ),
    "acacia_log": (
        [
            "..KKKKKKKKKKKKKKKK..",
            ".KGGgGGGGgGGGGGOOoK.",
            "KGGGgGGGGGGGgGOOOoOK",
            "KgGGGGgGGGGGGGOOOoOK",
            "KGGGGGGgGGgGGGOOOoOK",
            ".KKKKKKKKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (32, 26, 22, 255),
            "G": (116, 106, 96, 255),
            "g": (78, 70, 62, 255),
            "O": (214, 106, 48, 255),
            "o": (162, 72, 30, 255),
        },
    ),
    "nether_brick": (
        [
            "KKKKKKKKKKKKKKKK",
            "KEEEEEEEEEEEEEEK",
            "KBBBKBBBKBBBKBBK",
            "KKKKKKKKKKKKKKKK",
            "KBBBBBKBBBBBKBBK",
            "KKKKKKKKKKKKKKKK",
            "KBBBKBBBKBBBKBBK",
            "KKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (28, 10, 16, 255),
            "B": (72, 28, 38, 255),
            "E": (248, 134, 48, 255),
        },
    ),
    "magma_block": (
        [
            "KKKKKKKKKKKKKKKK",
            "KDDYDDDDDDDDDDDK",
            "KDDDYDDDDDDYDDDK",
            "KDDDDYOOYOOYDDDK",
            "KDDDDDOYOOODDDDK",
            "KDDDDYDDODDDDDDK",
            "KDDDYDDDDDDDDDDK",
            "KKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (24, 12, 12, 255),
            "D": (62, 30, 26, 255),
            "O": (244, 92, 24, 255),
            "Y": (255, 204, 62, 255),
        },
    ),
    "lava_pool": (
        [
            "KKKKKKKKKKKKKKKKKKKKKK",
            "KOOYYYYOOOYYOOOOYYYOKO",
            "KOYYYOOYYYYYOOYYYYOOOK",
            "KKKKKKKKKKKKKKKKKKKKKK",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (62, 18, 14, 255),
            "O": (238, 86, 20, 255),
            "Y": (255, 198, 52, 255),
        },
    ),
    "dripstone": (
        [
            "KKKKKKKKKKKKKKKK",
            "KSSKSSKSSKSSKSSK",
            "KSsK.KSSK.KSSKsK",
            ".KK..KSsK..KK.K.",
            ".....KSsK.......",
            "......KK........",
            "......WW........",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (48, 36, 28, 255),
            "S": (144, 114, 94, 255),
            "s": (104, 78, 62, 255),
            "W": (124, 212, 248, 255),
        },
    ),
    "glow_vine": (
        [
            "KKKKKKKKKKKKKKKK",
            "KGGKGGKGGKGGKGGK",
            ".KG..KG..KG..KG.",
            ".KY..KG..KY..KG.",
            ".KG..KY..KG..KY.",
            ".....KG......KG.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (22, 48, 22, 255),
            "G": (68, 158, 68, 255),
            "Y": (254, 218, 82, 255),
        },
    ),
    "frozen_icicle": (
        [
            "KKKKKKKKKKKKKKKKKK",
            "KWWKWWWWKWWKWWWWWK",
            "KWCW.KWCW..KWCW..K",
            ".KW..KWCW..KWCW...",
            ".....KCCW...KW....",
            "......KK..........",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (38, 92, 148, 255),
            "W": (236, 250, 255, 255),
            "C": (132, 218, 252, 255),
        },
    ),
    "end_crystal": (
        [
            "......KK......",
            ".....KPPK.....",
            "....KPWWPK....",
            "...KPWWWWPK...",
            "....KPWWPK....",
            ".....KPPK.....",
            "..KKKKKKKKKK..",
            ".KOOOOOOOOOOK.",
            ".KKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (20, 10, 32, 255),
            "P": (224, 108, 252, 255),
            "W": (255, 232, 255, 255),
            "O": (46, 32, 68, 255),
        },
    ),
    "shulker_box": (
        [
            ".KKKKKKKKKKKK.",
            "KPPPPPPPPPPPPK",
            "KPpPPPPPPPPpPK",
            "KKKKKKKKKKKKKK",
            "KCCKEECCEECKCK",
            "KPPPPPPPPPPPPK",
            "KPpPPPPPPPPpPK",
            ".KKKKKKKKKKKK.",
        ],
        {
            ".": (0, 0, 0, 0),
            "K": (34, 18, 44, 255),
            "P": (152, 102, 174, 255),
            "p": (112, 68, 134, 255),
            "C": (242, 232, 198, 255),
            "E": (24, 18, 26, 255),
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
