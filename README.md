# Dora's Adventure – The Endless Escape

A complete, offline 2D endless runner built with **Python 3** and **Pygame** (standard library + `pygame` only).

## Story
Dora, a curious girl, wanders into a mysterious forest and is chased by a fox that seems to be more than an animal. She must keep running across six enchanted worlds, dodge hazards, collect coins, grab power-ups, and survive as long as possible. The fox closes in whenever Dora stumbles and falls back during clean runs.

---

## Install & Run

### 1. Create a virtual environment (recommended)
```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### 2. Install dependency
```bash
pip install -r requirements.txt
```

### 3. Run the game
```bash
python main.py
```

### CLI Flags
| Flag | Description |
|---|---|
| `--windowed` | Force windowed display mode on startup |
| `--low-end` | Low-end performance profile (halves particle cap, disables extra parallax layers) |
| `--smoke-test` | Runs 600 headless frames (`SDL_VIDEODRIVER=dummy`) and exits with pass summary |

---

## Controls

| Action | WASD (default) | Arrows |
|---|---|---|
| Jump | `W` | `UP` |
| Slide | `S` | `DOWN` |
| Lane Up (Left) | `A` | `LEFT` |
| Lane Down (Right) | `D` | `RIGHT` |
| Pause | `ESC` | `ESC` |
| Restart | `R` | `R` |

Menu navigation always accepts Arrow keys, `Enter`, and mouse clicks.

### Rebinding & Layouts
Open **Settings → Controls** (from Main Menu or Pause menu):
- Toggle between **WASD** and **Arrows** instantly.
- Select any action, press `Enter` (or click) to enter listening mode, and press the new key (`ESC` cancels).
- Conflicts are never silently overwritten — press `S` to explicitly swap or `C`/`ESC` to cancel.
- **Pause** cannot be bound to an already-used key.
- Click **Apply** to persist changes under `data/settings.json`.

---

## How to Change Difficulty & Game Speed
Open **Settings → Gameplay**:
- **Difficulty:**
  - `Easy`: 1.4× obstacle gap, 0.8× fox speed, 0.5× catch-up rate, 100 px/s start speed
  - `Normal`: 1.0× gap, 1.0× fox speed, 1.0× catch-up, 120 px/s start speed
  - `Hard`: 0.75× gap, 1.25× fox speed, 1.5× catch-up, 140 px/s start speed
- **Game Speed:** `Slow` (0.75×), `Normal` (1.0×), `Fast` (1.25×)

---

## Stages & Graphics Modes

### Six Stages (unlocked automatically by distance, 1 m = 10 px)
1. **Green Jungle** (0 m) — Logs, rocks, hanging branches, vines & birds
2. **Golden Plains** (400 m) — Fences, haystacks, carts, windmills & wheat
3. **Cherry Blossom Forest** (900 m) — Tree roots, floating platforms & falling petals
4. **Dark Swamp** (1500 m) — Water pits, poison plants, broken bridges, fog & crocodile silhouettes
5. **Forgotten Village** (2200 m) — Barrels, crates, carts, houses & market stalls
6. **Midnight Forest** (3000 m) — Fallen branches, shadows, glowing mushrooms & fireflies

After Stage 6 (3700 m+), stages 2–6 loop endlessly with +10% difficulty per loop. Unlocked stages can be launched directly from **Stage Select**.

### Three Graphics Modes (switchable live mid-run)
- **8-bit Retro (`retro8`):** 320×180 nearest-neighbor pixel-perfect scaling, hand-authored pixel-art grids, bitmap glyph font, optional CRT scanlines & flicker
- **16-bit Classic (`classic16`):** 480×270 nearest-neighbor scaling, richer banded skies & smooth pixel panels
- **Modern Cartoon (`modern`):** Native window resolution, smooth vector cartoon characters, gradient skies, soft alpha particles

---

## Power-Ups
- **Speed Boost** (Yellow, 6 s): +40% scroll speed
- **Shield** (Cyan, 15 s): Absorbs one collision, then breaks
- **Coin Magnet** (Magenta, 8 s): Pulls coins within 120 px
- **Fox Repellent** (Green, 5 s): Pushes fox back 150 px and blocks gap shrinking for 5 s
- **Double Coins** (Gold, 10 s): Coin value ×2

---

## Optional Asset Replacement Guide
The game ships with complete procedural and pixel-art fallbacks and runs with an empty `assets/` directory. To override any visual or sound, drop files at the paths below:

| Folder | Filename pattern | Recommended size / format |
|---|---|---|
| `assets/characters/` | `dora_<state>_<frame>.png` (`run` 0–5, `jump` 0–1, `slide` 0, `fall` 0, `hit` 0–1, `land` 0–1) | 16×18 to 64×72 PNG (RGBA) |
| `assets/fox/` | `fox_<state>_<frame>.png` (`run` 0–3, `snarl` 0–1, `lunge` 0–1, `hop` 0–1) | 24×12 to 96×48 PNG (RGBA) |
| `assets/backgrounds/<stage>/` | `sky.png` (`jungle`, `plains`, `cherry`, `swamp`, `village`, `midnight`) | 320×180 or 960×540 PNG |
| `assets/obstacles/` | `<kind>.png` (`log`, `rock`, `branch`, `fence`, `haystack`, `cart`, `root`, `floating_platform`, `water_pit`, `poison_plant`, `broken_bridge`, `barrel`, `crate`, `fallen_branch`, `shadow`) | ~16×14 to 48×36 PNG (RGBA) |
| `assets/collectibles/` | `coin.png` | 12×12 to 32×32 PNG (RGBA) |
| `assets/powerups/` | `<kind>.png` (`speed_boost`, `shield`, `coin_magnet`, `fox_repellent`, `double_coins`) | 16×16 to 48×48 PNG (RGBA) |
| `assets/music/` | `<stage>.ogg` or `<stage>.wav` | Stereo/Mono OGG or WAV loop |
| `assets/sounds/` | `<sfx>.wav` or `<sfx>.ogg` (`jump`, `slide`, `coin`, `hit`, `fox_growl`, `ui_click`, `stage_transition`, `powerup_*`) | Mono 22050 Hz WAV/OGG |

Missing or corrupted files automatically fall back to built-in pixel-art / procedural graphics and synthesized audio.

---

## Save Files & Recovery
- `data/settings.json` — Settings and custom keybindings (written atomically via `.tmp` + `os.replace`)
- `data/save.json` — High score, best distance, total coins, and unlocked stages
- Resetting settings defaults **never** erases `save.json` progression.
- Corrupted JSON files are backed up to `*.corrupt.bak` and recreated safely.

---

## Running Tests
```bash
python -m pytest -v
python main.py --smoke-test
python main.py --smoke-test --low-end
```

Test suites:
- `tests/test_core_loop.py` — Lane interpolation, jump peak/airtime, slide hitbox reduction
- `tests/test_fox_logic.py` — Danger meter bounds, hit penalty, shield, 5 s clean run recovery, snarl, repellent, coin hop, catch lunge
- `tests/test_spawner_fairness.py` — Verifies 10,000 generated windows across all 6 stages and 3 difficulties
- `tests/test_environments.py` — Renders all 6 stages across all 3 graphics modes
- `tests/test_powerups.py` — Activation, replacement, expiry, shield break, magnet pull, double coins, window uniqueness
- `tests/test_graphics_modes.py` — Mid-run mode switching, CRT overlay, accessibility flags
- `tests/test_keybindings.py` — Layouts, simultaneous inputs, conflict/swap, persistence, no hardcoded player keys
- `tests/test_save_system.py` — Atomic saves, corrupt JSON backups, looping progression, reset isolation, procedural WAV checks

---

## Credits
Built autonomously for college project presentation using Python 3 and Pygame. All sprites, parallax environments, bitmap fonts, and chiptune audio are procedurally generated or hand-authored inside the repository.
