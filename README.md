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
| Special Boost | `E` (or HUD button) | `E` (or HUD button) |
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

### 14 Minecraft-Inspired Biomes (unlocked automatically by distance, 1 m = 10 px)
1. **Green Jungle** (0 m) — Logs, fallen trees, bamboo clusters, rocks, hanging branches
2. **Golden Plains** (300 m) — Fences, haystacks, carts, windmills & meadows
3. **Cherry Blossom Grove** (650 m) — Tree roots, floating platforms, torii gates & falling petals
4. **Desert Dunes** (1000 m) — Pyramids, saguaro cacti, sandstone temple blocks & dunes
5. **Dark Swamp** (1350 m) — Water pits, poison plants, broken bridges, fog & croc eyes
6. **Snowy Taiga** (1700 m) — Snow-capped spruces, snow drifts, ice spikes & icicles
7. **Mesa Badlands** (2050 m) — Striped terracotta pillars, canyon mesas & mine shaft arches
8. **Savanna Plateau** (2400 m) — Flat-topped acacia trees, acacia logs & dusk skies
9. **Forgotten Village** (2750 m) — Barrels, crates, lit houses, market stalls & lanterns
10. **Crimson Nether** (3100 m) — Nether brick pillars, magma blocks, lava pools & lava waterfalls
11. **Lush Caves** (3450 m) — Underground moss ceiling, dripstone, glow-berry vines & spores
12. **Midnight Forest** (3800 m) — Moonlit pines, fallen branches, shadows & fireflies
13. **Ice Spikes Tundra** (4150 m) — Aurora borealis, towering blue ice spires & icicles
14. **The End Void** (4500 m) — Obsidian towers, End crystals, shulker boxes & floating islands

After 5000 m, biomes 2–14 loop endlessly with +10% difficulty per loop. Unlocked biomes can be launched directly from **Stage Select** (scrollable with biome color swatches).

### Fox Chase Speed Rule
- Before **1 km (1000 m):** the fox closes at a **constant, steady speed**.
- After **1 km (1000 m):** fox closing speed **gradually increases** with distance beyond 1000 m.
- Clean 5-second runs always push the fox back (+30 px).

### Three Graphics Modes (switchable live mid-run)
- **8-bit Retro (`retro8`):** 320×180 nearest-neighbor pixel-perfect scaling, hand-authored 18×22 Dora & 28×15 Fox pixel-art grids, bitmap glyph font, optional CRT scanlines & flicker
- **16-bit Classic (`classic16`):** 480×270 nearest-neighbor scaling, richer banded skies, dedicated higher-detail cel-pixel character sprites (44×42 Dora, 54×32 Fox), and smooth pixel panels
- **Modern Cartoon (`modern`):** Native window resolution, cel-outlined vector Dora & 4-legged galloping Fox with spirit-eye glow, gradient skies, soft alpha particles

### Minecraft Skin System (Player Model)
- **Skins Menu:** Open **Skins** from the Main Menu for a live animated pedestal preview of **Dora (Native)**, built-in skins (`Dora MC`, `Steve`, `Alex (Slim)`, `Fox Hoodie`), and any custom PNGs in `assets/skins/`. Toggle **MC Overlay** and **MC Arms** right inside the menu!
- **Built-in 64×64 skins:** `Dora MC` (pink shirt, orange shorts, purple backpack + Map), `Steve`, `Alex (Slim)` (3 px arms), and `Fox Hoodie`
- **Custom PNG skins:** Drop any standard **64×64** (modern) or **64×32** (legacy, auto-mirrored) Minecraft Java Edition `.png` skin into `assets/skins/`. The game auto-discovers it in **Settings → Graphics → MC Skin**.
- **Overlay layer toggle:** Turn **MC Overlay** ON/OFF to show or hide the 2nd layer (hat, jacket, sleeves, pants).
- **Arm model:** `Auto` (detects slim 3 px vs. classic 4 px arms automatically), `Classic`, or `Slim`.
- Invalid or corrupted skin PNGs safely fall back to `Dora MC` without crashing.

---

## Power-Ups & Special Boost
Power-ups spawn roughly every **12 seconds** (first pickup around **5 seconds**):
- **Speed Boost** (Yellow, 6 s): +40% scroll speed
- **Shield** (Cyan, 15 s): Absorbs one collision, then breaks
- **Skateboard** (Teal, 12 s): +20% speed, drawn under Dora's feet, absorbs one collision ("Board Saved You!")
- **Coin Magnet** (Magenta, 8 s): Pulls coins within 125 px
- **Fox Repellent** (Green, 5 s): Pushes fox back 150 px and blocks gap shrinking for 5 s
- **Double Coins** (Gold, 10 s): Coin value ×2

### Special Boost (20-Coin Charge)
- Collecting **20 coins** charges the glowing **BOOST** button in the bottom-right corner — **your coin count stays the same (coins are never spent!)**.
- Press **`E`** (rebindable) or click the **BOOST** button for a **5-second Turbo Boost**: +65% speed, pushes the fox back 120 px, and smashes straight through obstacles for +25 bonus score each!

---

## Optional Asset Replacement Guide
The game ships with complete procedural and pixel-art fallbacks and runs with an empty `assets/` directory. To override any visual or sound, drop files at the paths below:

| Folder | Filename pattern | Recommended size / format |
|---|---|---|
| `assets/characters/` | `dora_<state>_<frame>.png` (`run` 0–5, `jump` 0–1, `slide` 0, `fall` 0, `hit` 0–1, `land` 0–1) | 16×18 to 64×72 PNG (RGBA) |
| `assets/skins/` | `<skin_name>.png` (standard Minecraft skin) | 64×64 (modern) or 64×32 (legacy) PNG |
| `assets/fox/` | `fox_<state>_<frame>.png` (`run` 0–3, `snarl` 0–1, `lunge` 0–1, `hop` 0–1) | 24×12 to 96×48 PNG (RGBA) |
| `assets/backgrounds/<stage>/` | `sky.png` (`jungle`, `plains`, `cherry`, `swamp`, `village`, `midnight`) | 320×180 or 960×540 PNG |
| `assets/obstacles/` | `<kind>.png` (`log`, `fallen_tree`, `rock`, `branch`, `fence`, `haystack`, `cart`, `cactus`, `root`, `floating_platform`, `water_pit`, `poison_plant`, `broken_bridge`, `barrel`, `crate`, `fallen_branch`, `shadow`) | ~16×14 to 48×36 PNG (RGBA) |
| `assets/collectibles/` | `coin.png` | 12×12 to 32×32 PNG (RGBA) |
| `assets/powerups/` | `<kind>.png` (`speed_boost`, `shield`, `coin_magnet`, `fox_repellent`, `double_coins`) | 16×16 to 48×48 PNG (RGBA) |
| `assets/music/` | `<stage>.ogg` or `<stage>.wav` | Stereo/Mono OGG or WAV loop |
| `assets/sounds/` | `<sfx>.wav` or `<sfx>.ogg` (`jump`, `slide`, `land`, `footstep`, `lane_switch`, `coin`, `hit`, `shield_break`, `fox_growl`, `fox_lunge`, `ui_click`, `menu_move`, `stage_transition`, `new_record`, `game_over`, `powerup_*`, `env_*`) | Mono 22050 Hz WAV/OGG |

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
- `tests/test_minecraft_skin.py` — Built-in & custom Minecraft skins, slim/classic detection, 64×32 legacy mirroring, corrupt PNG fallback, articulated rendering, and distinct Dora/Fox models across all 3 modes
- `tests/test_audio_and_obstacles.py` — 2-voice music & SFX WAV generation, visual indicators, ambient cues, and rendering all 17 obstacle types (including `cactus` and `fallen_tree`) across all 3 modes
- `tests/test_gameplay_upgrades.py` — 2-lane road, fox long-run fairness balance, jump-matched coin arcs, skateboard power-up & faster spawns, 20-coin non-spending boost & obstacle smashing, and dedicated Skins menu
- `tests/test_biomes_and_fox_ramp.py` — All 14 Minecraft-inspired biomes, all 31 biome-specific obstacles across all 3 graphics modes, constant fox speed `< 1000m` with gradual ramp `> 1000m`, biome music WAVs, and upgraded Skill Cards UI

---

## Project Structure
```text
DorasAdventure/
├── main.py                    # Thin CLI & Pygame entry point
├── dora/                      # Game package
│   ├── game.py                # Lean Game state machine & controller
│   ├── gameplay.py            # Simulation loop, biomes, boost & collisions
│   ├── renderer.py            # World entities, characters, skateboard & frame render
│   ├── menus.py               # Menus, Skins, Stage Select, Pause, Game Over & input
│   ├── settings_menu.py       # Settings tabs schema, adjustments & renderer
│   ├── ui.py                  # SafeFont, themes, panels, buttons & HUD
│   ├── audio.py               # Synthesized music/SFX & asset loader
│   ├── background.py          # Parallax biome backgrounds & transitions
│   ├── collectibles.py        # Coins & jump arcs
│   ├── display_manager.py     # Window/fullscreen/FPS limit handling
│   ├── fox.py                 # Chasing fox AI & ramp logic
│   ├── graphics_manager.py    # 8-bit/16-bit/Modern scaling & CRT overlay
│   ├── keybinding_manager.py  # Rebindable controls & conflict swap
│   ├── obstacles.py           # Obstacle definitions & fair spawner
│   ├── particles.py           # Particles & floating text pool
│   ├── player.py              # Player physics & animation states
│   ├── powerups.py            # Power-up spawning & timers
│   ├── save_system.py         # Atomic JSON save/recovery
│   ├── settings.py            # Constants, paths & difficulty tables
│   ├── settings_manager.py    # Settings persistence & working copy
│   ├── stages.py              # 14 biome definitions
│   └── sprites/               # Pixel art, procedural art, obstacles & MC skins
├── scripts/
│   └── package_release.py     # Builds a clean zip without local/ignored files
├── tests/                     # Pytest test suite
├── assets/                    # Optional asset overrides
├── LICENSE                    # MIT License
└── requirements.txt
```

## Packaging a Clean Shareable Zip
Do **not** zip the raw project folder directly, because it may include `.venv/`, `__pycache__/`, `.pytest_cache/`, `data/save.json`, and `data/settings.json`. Instead run:
```bash
python scripts/package_release.py
```
This outputs `dist/DorasAdventure-clean.zip` with only source files, docs, tests, `LICENSE`, and `assets/` — excluding virtual environments, caches, and personal save/settings data.

(If you use git, `git archive --format=zip --output=dist/DorasAdventure-clean.zip HEAD` also creates a clean archive of committed files.)

---

## License
Licensed under the **MIT License** — see [LICENSE](LICENSE).

## Credits
Built autonomously for college project presentation using Python 3 and Pygame. All sprites, parallax environments, bitmap fonts, and chiptune audio are procedurally generated or hand-authored inside the repository.
