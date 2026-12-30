"""Menu screens, navigation, skin selector helpers, and polished UI renderers."""
from __future__ import annotations

import math
from typing import TYPE_CHECKING, List, Tuple

import pygame

from dora import settings, ui
from dora.settings_menu import (
    SETTINGS_TABS,
    activate_settings_footer,
    adjust_setting,
    build_settings_rows,
)
from dora.stages import STAGES, StageDef

if TYPE_CHECKING:
    from dora.game import Game

# Signature twilight-purple forest & mountain backdrop for Main Menu, Skins, and How to Play
MENU_STAGE = StageDef(
    index=-1,
    id="cherry",
    name="Twilight Grove",
    unlock_m=0,
    difficulty_mult=1.0,
    music_id="cherry",
    obstacles=("root", "floating_platform", "log"),
    pattern_weights={"single": 1},
    sky_top=(46, 26, 86),
    sky_bottom=(154, 92, 168),
    far_color=(72, 42, 108),
    mid_color=(112, 58, 134),
    near_color=(56, 28, 76),
    ground_color=(54, 34, 72),
    lane_color=(88, 56, 114),
    accent_color=(248, 198, 224),
    retro_sky=(86, 48, 128),
    retro_ground=(52, 32, 70),
    particle_type="petal",
    subtitle="",
)

_VEIL_CACHE: dict[Tuple[int, int, int], pygame.Surface] = {}
_PREVIEW_CACHE: dict[Tuple[str, int, int, bool], pygame.Surface] = {}
_OUTLINE_TEXT_CACHE: dict[tuple, pygame.Surface] = {}
_PILL_BG_CACHE: dict[Tuple[int, int, int], pygame.Surface] = {}
_BTN_BG_CACHE: dict[Tuple[int, int, Tuple[int, int, int, int], int], pygame.Surface] = {}


def _get_veil(size: Tuple[int, int], alpha: int = 86) -> pygame.Surface:
    key = (size[0], size[1], alpha)
    cached = _VEIL_CACHE.get(key)
    if cached is not None:
        return cached
    veil = pygame.Surface(size, pygame.SRCALPHA)
    veil.fill((18, 10, 34, alpha))
    if len(_VEIL_CACHE) < 16:
        _VEIL_CACHE[key] = veil
    return veil


def _get_stage_preview(stage: StageDef, w: int, h: int, locked: bool) -> pygame.Surface:
    """Cached miniature environment preview card for Stage Select."""
    key = (stage.id, w, h, locked)
    cached = _PREVIEW_CACHE.get(key)
    if cached is not None:
        return cached
    surf = pygame.Surface((w, h))
    mid_y = max(2, int(h * 0.62))
    # Soft sky gradient
    for y in range(mid_y):
        t = y / max(1, mid_y - 1)
        col = (
            int(stage.sky_top[0] + (stage.sky_bottom[0] - stage.sky_top[0]) * t),
            int(stage.sky_top[1] + (stage.sky_bottom[1] - stage.sky_top[1]) * t),
            int(stage.sky_top[2] + (stage.sky_bottom[2] - stage.sky_top[2]) * t),
        )
        pygame.draw.line(surf, col, (0, y), (w, y))
    # Far mountain silhouette
    pygame.draw.polygon(surf, stage.far_color, [(0, mid_y), (w // 4, max(2, mid_y // 3)), (w // 2, mid_y)])
    pygame.draw.polygon(surf, stage.mid_color, [(w // 3, mid_y), (int(w * 0.72), max(2, int(mid_y * 0.25))), (w, mid_y)])
    # Tiny sun/moon glint
    if w >= 20 and h >= 14:
        pygame.draw.circle(surf, stage.accent_color, (int(w * 0.8), max(3, int(h * 0.24))), max(2, h // 8))
    # Ground & horizon highlight
    pygame.draw.rect(surf, stage.ground_color, (0, mid_y, w, h - mid_y))
    pygame.draw.line(surf, stage.accent_color, (0, mid_y), (w, mid_y), 1)
    if locked:
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((14, 12, 22, 165))
        surf.blit(dim, (0, 0))
    if len(_PREVIEW_CACHE) < 64:
        _PREVIEW_CACHE[key] = surf
    return surf


def _draw_lock_icon(surf: pygame.Surface, cx: int, cy: int, size: int, color: Tuple[int, int, int]) -> None:
    s = max(4, size)
    bw = max(6, int(s * 0.9))
    bh = max(5, int(s * 0.65))
    shackle = pygame.Rect(cx - bw // 3, cy - bh, (bw * 2) // 3, bh)
    pygame.draw.arc(surf, color, shackle, 0.0, math.pi, max(1, s // 5))
    body = pygame.Rect(cx - bw // 2, cy - bh // 2 + 1, bw, bh)
    pygame.draw.rect(surf, color, body, border_radius=max(1, s // 6))


def _get_pill_bg(size: Tuple[int, int], radius: int) -> pygame.Surface:
    key = (size[0], size[1], radius)
    cached = _PILL_BG_CACHE.get(key)
    if cached is not None:
        return cached
    s = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(s, (24, 14, 44, 175), s.get_rect(), border_radius=radius)
    if len(_PILL_BG_CACHE) < 32:
        _PILL_BG_CACHE[key] = s
    return s


def _get_btn_bg(size: Tuple[int, int], bg_c: Tuple[int, int, int, int], radius: int) -> pygame.Surface:
    key = (size[0], size[1], bg_c, radius)
    cached = _BTN_BG_CACHE.get(key)
    if cached is not None:
        return cached
    s = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(s, bg_c, s.get_rect(), border_radius=radius)
    if len(_BTN_BG_CACHE) > 256:
        _BTN_BG_CACHE.clear()
    _BTN_BG_CACHE[key] = s
    return s


def _draw_outlined_text(
    surf: pygame.Surface,
    font: ui.SafeFont,
    text: str,
    center: Tuple[int, int],
    max_width: int,
    antialias: bool,
    color: Tuple[int, int, int],
    outline_color: Tuple[int, int, int] = (24, 12, 42),
    outline_px: int = 2,
) -> pygame.Rect:
    """Cached transparent text with a subtle retro dark outline (zero per-frame re-render)."""
    key = (font.size, font.pixel, text, int(max_width), bool(antialias), tuple(color), tuple(outline_color), int(outline_px))
    cached = _OUTLINE_TEXT_CACHE.get(key)
    if cached is None:
        fg = ui.fit_text(font, text, max_width, antialias, color)
        op = max(0, int(outline_px))
        cw, ch = fg.get_width() + op * 2, fg.get_height() + op * 2
        cached = pygame.Surface((cw, ch), pygame.SRCALPHA)
        if op > 0:
            out = ui.fit_text(font, text, max_width, antialias, outline_color)
            for ox, oy in ((0, op), (op * 2, op), (op, 0), (op, op * 2), (op * 2, op * 2)):
                cached.blit(out, (ox, oy))
        cached.blit(fg, (op, op))
        if len(_OUTLINE_TEXT_CACHE) > 128:
            _OUTLINE_TEXT_CACHE.clear()
        _OUTLINE_TEXT_CACHE[key] = cached
    rect = cached.get_rect(center=center)
    surf.blit(cached, rect.topleft)
    return rect


def skin_choices(game: Game) -> List[Tuple[str, str]]:
    """Return [(choice_id, display_label)] for Dora + all Minecraft skins."""
    choices: List[Tuple[str, str]] = [("dora", "Dora (Native)")]
    for sid in game.sprites.mc_skins.list_skin_ids():
        choices.append((sid, f"MC: {game.sprites.mc_skins.get_skin_label(sid)}"))
    return choices


def current_skin_choice_idx(game: Game, choices: List[Tuple[str, str]]) -> int:
    """Return index of currently selected player model/skin in choices."""
    g = game.settings_mgr.saved["graphics"]
    if g.get("player_model") != "minecraft":
        return 0
    cur = g.get("mc_skin", "dora_mc")
    for i, (cid, _lbl) in enumerate(choices):
        if cid == cur:
            return i
    return 1 if len(choices) > 1 else 0


def apply_skin_choice(game: Game, choice_id: str) -> None:
    """Persist the selected player model / Minecraft skin immediately."""
    if choice_id == "dora":
        game.settings_mgr.set_working("graphics", "player_model", "dora")
    else:
        game.settings_mgr.set_working("graphics", "player_model", "minecraft")
        game.settings_mgr.set_working("graphics", "mc_skin", choice_id)
    game.settings_mgr.apply()
    game.audio.play_sfx("ui_click", "ui")


def adjust_skins_row(game: Game, row: int, direction: int = 1) -> None:
    """Adjust the active control row in the Character & Skins menu."""
    choices = skin_choices(game)
    if row == 0:
        idx = current_skin_choice_idx(game, choices)
        new_id = choices[(idx + direction) % len(choices)][0]
        apply_skin_choice(game, new_id)
    elif row == 1:
        cur = bool(game.settings_mgr.saved["graphics"].get("mc_overlay", True))
        game.settings_mgr.set_working("graphics", "mc_overlay", not cur)
        game.settings_mgr.apply()
        game.audio.play_sfx("ui_click", "ui")
    elif row == 2:
        opts = ["auto", "classic", "slim"]
        cur = game.settings_mgr.saved["graphics"].get("mc_arm_model", "auto")
        idx = opts.index(cur) if cur in opts else 0
        game.settings_mgr.set_working("graphics", "mc_arm_model", opts[(idx + direction) % len(opts)])
        game.settings_mgr.apply()
        game.audio.play_sfx("ui_click", "ui")
    elif row == 3:
        game._set_state(game.STATE_MENU)


def _stage_select_entries(game: Game) -> List[Tuple[StageDef | None, bool, int]]:
    """Build full list of (StageDef|None for Back, unlocked_flag, logical_index)."""
    unlocked_set = set(game.save_sys.unlocked_stages)
    out: List[Tuple[StageDef | None, bool, int]] = []
    for st in STAGES:
        out.append((st, st.index in unlocked_set, st.index))
    out.append((None, True, len(STAGES)))
    return out


def handle_mouse_hover(game: Game, pos: Tuple[int, int]) -> None:
    """Update highlighted menu item from cursor position."""
    rp = game._to_render_pos(pos)
    for i, r in enumerate(game._btn_rects):
        if r.collidepoint(rp):
            if game.state == game.STATE_MENU:
                if game.menu_idx != i:
                    game.menu_idx = i
                    game.audio.play_sfx("menu_move", "ui")
            elif game.state == game.STATE_STAGE_SELECT:
                vis = getattr(game, "_stage_visible_indices", [])
                if i < len(vis):
                    game.stage_sel_idx = vis[i]
            elif game.state == game.STATE_PAUSED:
                game.pause_idx = i
            elif game.state == game.STATE_GAME_OVER:
                game.gameover_idx = i
    if game.state == game.STATE_SKINS:
        for i, r in enumerate(game._skin_btn_rects):
            if r.collidepoint(rp):
                game.skins_row = i
    if game.state == game.STATE_SETTINGS:
        for i, r in enumerate(game._row_rects):
            if r.collidepoint(rp) and i < len(game._visible_row_indices):
                game.settings_row = game._visible_row_indices[i]


def handle_mouse_click(game: Game, pos: Tuple[int, int]) -> None:
    """Handle left mouse clicks across HUD boost button and all menu screens."""
    rp = game._to_render_pos(pos)
    if game.state in (game.STATE_PLAYING, game.STATE_STAGE_INTRO):
        if game._boost_btn_rect.collidepoint(rp):
            game.activate_special_boost()
        return
    if game.state == game.STATE_MENU:
        for i, r in enumerate(game._btn_rects):
            if r.collidepoint(rp):
                game.menu_idx = i
                activate_menu_item(game)
                return
    elif game.state == game.STATE_SKINS:
        for i, r in enumerate(game._skin_btn_rects):
            if r.collidepoint(rp):
                game.skins_row = i
                direction = -1 if (i == 0 and rp[0] < r.centerx) else 1
                adjust_skins_row(game, i, direction)
                return
    elif game.state == game.STATE_STAGE_SELECT:
        for i, r in enumerate(game._btn_rects):
            if r.collidepoint(rp):
                vis = getattr(game, "_stage_visible_indices", [])
                game.stage_sel_idx = vis[i] if i < len(vis) else i
                activate_stage_select(game)
                return
    elif game.state == game.STATE_HOW_TO:
        game._set_state(game.STATE_MENU)
    elif game.state == game.STATE_PAUSED:
        for i, r in enumerate(game._btn_rects):
            if r.collidepoint(rp):
                game.pause_idx = i
                activate_pause_item(game)
                return
    elif game.state == game.STATE_GAME_OVER:
        for i, r in enumerate(game._btn_rects):
            if r.collidepoint(rp):
                game.gameover_idx = i
                activate_gameover_item(game)
                return
    elif game.state == game.STATE_SETTINGS:
        for i, r in enumerate(game._tab_rects):
            if r.collidepoint(rp):
                game.settings_tab = i
                game.settings_row = 0
                game.settings_scroll = 0
                if SETTINGS_TABS[i] == "Graphics":
                    game.sprites.reload_skins()
                game.audio.play_sfx("ui_click", "ui")
                return
        rows = build_settings_rows(game)
        for i, r in enumerate(game._row_rects):
            if r.collidepoint(rp) and i < len(game._visible_row_indices):
                row_idx = game._visible_row_indices[i]
                game.settings_row = row_idx
                direction = -1 if rp[0] < r.centerx else 1
                adjust_setting(game, rows[row_idx], direction if rows[row_idx][2] in ("slider", "cycle") else 1)
                return
        for i, r in enumerate(game._footer_rects):
            if r.collidepoint(rp):
                activate_settings_footer(game, i)
                return


def handle_keydown(game: Game, key: int) -> None:
    """Handle keyboard navigation and shortcut actions for all game states."""
    if game.state == game.STATE_MENU:
        if key in (pygame.K_UP, pygame.K_w):
            game.menu_idx = (game.menu_idx - 1) % 6
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_DOWN, pygame.K_s):
            game.menu_idx = (game.menu_idx + 1) % 6
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            game.audio.play_sfx("ui_click", "ui")
            activate_menu_item(game)
        elif key == pygame.K_ESCAPE:
            game.running = False
    elif game.state == game.STATE_SKINS:
        if key in (pygame.K_UP, pygame.K_w):
            game.skins_row = (game.skins_row - 1) % 4
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_DOWN, pygame.K_s):
            game.skins_row = (game.skins_row + 1) % 4
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_LEFT, pygame.K_a):
            adjust_skins_row(game, game.skins_row, -1)
        elif key in (pygame.K_RIGHT, pygame.K_d):
            adjust_skins_row(game, game.skins_row, 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            adjust_skins_row(game, game.skins_row, 1)
        elif key == pygame.K_ESCAPE:
            game._set_state(game.STATE_MENU)
    elif game.state == game.STATE_STAGE_SELECT:
        count = len(STAGES) + 1
        if key in (pygame.K_UP, pygame.K_w):
            game.stage_sel_idx = (game.stage_sel_idx - 1) % count
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_DOWN, pygame.K_s):
            game.stage_sel_idx = (game.stage_sel_idx + 1) % count
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            activate_stage_select(game)
        elif key == pygame.K_ESCAPE:
            game._set_state(game.STATE_MENU)
    elif game.state == game.STATE_HOW_TO:
        if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            game._set_state(game.STATE_MENU)
    elif game.state == game.STATE_SETTINGS:
        rows = build_settings_rows(game)
        if key == pygame.K_TAB:
            game.settings_tab = (game.settings_tab + 1) % len(SETTINGS_TABS)
            game.settings_row = 0
            game.settings_scroll = 0
            if SETTINGS_TABS[game.settings_tab] == "Graphics":
                game.sprites.reload_skins()
        elif key == pygame.K_UP:
            game.settings_row = (game.settings_row - 1) % len(rows)
        elif key == pygame.K_DOWN:
            game.settings_row = (game.settings_row + 1) % len(rows)
        elif key == pygame.K_LEFT:
            adjust_setting(game, rows[game.settings_row], -1)
        elif key == pygame.K_RIGHT:
            adjust_setting(game, rows[game.settings_row], 1)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            adjust_setting(game, rows[game.settings_row], 1)
        elif key == pygame.K_ESCAPE:
            activate_settings_footer(game, 1)
    elif game.state in (game.STATE_PLAYING, game.STATE_STAGE_INTRO):
        if game.input_mgr.is_just_pressed("boost"):
            game.activate_special_boost()
        elif game.input_mgr.is_just_pressed("pause"):
            game.state = game.STATE_PAUSED
            game.pause_idx = 0
        elif game.input_mgr.is_just_pressed("restart"):
            game.start_new_run()
    elif game.state == game.STATE_PAUSED:
        if key in (pygame.K_UP, pygame.K_w):
            game.pause_idx = (game.pause_idx - 1) % 4
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_DOWN, pygame.K_s):
            game.pause_idx = (game.pause_idx + 1) % 4
            game.audio.play_sfx("menu_move", "ui")
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            game.audio.play_sfx("ui_click", "ui")
            activate_pause_item(game)
        elif game.input_mgr.is_just_pressed("pause"):
            game.state = game.STATE_PLAYING
        elif game.input_mgr.is_just_pressed("restart"):
            game.start_new_run()
    elif game.state == game.STATE_GAME_OVER:
        if key in (pygame.K_UP, pygame.K_LEFT, pygame.K_w, pygame.K_a):
            game.gameover_idx = (game.gameover_idx - 1) % 2
        elif key in (pygame.K_DOWN, pygame.K_RIGHT, pygame.K_s, pygame.K_d):
            game.gameover_idx = (game.gameover_idx + 1) % 2
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            activate_gameover_item(game)
        elif game.input_mgr.is_just_pressed("restart"):
            game.start_new_run()
        elif key == pygame.K_ESCAPE:
            game._set_state(game.STATE_MENU)


def activate_menu_item(game: Game) -> None:
    if game.menu_idx == 0:
        game.start_new_run()
    elif game.menu_idx == 1:
        game.skins_row = 0
        game.sprites.reload_skins()
        game._set_state(game.STATE_SKINS)
    elif game.menu_idx == 2:
        game.stage_sel_idx = 0
        game._stage_scroll = 0
        game._set_state(game.STATE_STAGE_SELECT)
    elif game.menu_idx == 3:
        game._set_state(game.STATE_HOW_TO)
    elif game.menu_idx == 4:
        game.return_state = game.STATE_MENU
        game.settings_scroll = 0
        game.sprites.reload_skins()
        game._set_state(game.STATE_SETTINGS)
    elif game.menu_idx == 5:
        game.running = False


def activate_stage_select(game: Game) -> None:
    unlocked_set = set(game.save_sys.unlocked_stages)
    if game.stage_sel_idx < len(STAGES):
        if game.stage_sel_idx in unlocked_set:
            game.start_new_run(game.stage_sel_idx)
        else:
            game.audio.play_sfx("hit", "ui")
            game._show_status(f"Reach {STAGES[game.stage_sel_idx].unlock_m}m to unlock {STAGES[game.stage_sel_idx].name}!")
    else:
        game._set_state(game.STATE_MENU)


def activate_pause_item(game: Game) -> None:
    if game.pause_idx == 0:
        game.state = game.STATE_PLAYING
    elif game.pause_idx == 1:
        game.start_new_run()
    elif game.pause_idx == 2:
        game.return_state = game.STATE_PAUSED
        game.settings_scroll = 0
        game.sprites.reload_skins()
        game._set_state(game.STATE_SETTINGS)
    else:
        game._set_state(game.STATE_MENU)


def activate_gameover_item(game: Game) -> None:
    if game.gameover_idx == 0:
        game.start_new_run()
    else:
        game._set_state(game.STATE_MENU)


def draw_menu(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_lg) -> None:
    """Polished purple-forest Main Menu with golden title, animated characters, smooth buttons & safe footer."""
    rw, rh = surf.get_size()
    sx, sy = game.gfx.get_scales((rw, rh))
    reduced = bool(game.settings_mgr.get("accessibility", "reduced_motion"))
    t = 0.0 if reduced else game.bg.anim_time
    enter_t = 1.0 if reduced else min(1.0, getattr(game, "menu_anim_time", 1.0) / 0.45)
    enter_ease = 1.0 - (1.0 - enter_t) ** 3

    # Subtle twilight veil for crisp contrast over the living purple forest
    surf.blit(_get_veil((rw, rh), 82), (0, 0))

    # --- Header: Golden Title with crisp dark outline + aligned subtitle ---
    title_y = int(rh * (0.14 - 0.035 * (1.0 - enter_ease)))
    outline_px = max(1, int(round(sy * 0.7)))
    title_rect = _draw_outlined_text(
        surf, font_lg, "DORA'S ADVENTURE", (rw // 2, title_y),
        int(rw * 0.84), theme.antialias, theme.accent, (28, 12, 48), outline_px,
    )
    sub_y = title_rect.bottom + max(3, int(rh * 0.018))
    _draw_outlined_text(
        surf, font_sm, "The Endless Escape", (rw // 2, sub_y),
        int(rw * 0.65), theme.antialias, (242, 232, 255), (28, 12, 48), max(1, outline_px // 2),
    )

    # --- Characters with grounded soft shadows, breathing & idle-running animation ---
    char_ground_y = int(rh * 0.785)
    char_scale = max(0.9, min(1.35, (rw / max(1, rh)) * 0.72))
    # Keep characters clearly outside the center button column even on narrow/4:3 windows
    btn_w = max(116, min(int(rw * 0.34), int(rh * 0.62)))
    side_margin = max(10, (rw - btn_w) // 4)
    fox_x = max(int(rw * 0.11), side_margin)
    dora_x = min(int(rw * 0.89), rw - side_margin)

    # Soft ground shadows beneath both companions
    sh_w = max(20, int(24 * sx * char_scale))
    sh_h = max(4, int(5.5 * sy))
    fox_bob = 0.0 if reduced else math.sin(t * 3.8) * 1.6 * sy
    dora_frame = int(t * 9.5) % 6
    fox_frame = int(t * 6.5) % 4
    pygame.draw.ellipse(surf, (22, 12, 34), (int(fox_x - sh_w * 0.56), int(char_ground_y - sh_h * 0.5), int(sh_w * 1.12), sh_h))
    pygame.draw.ellipse(surf, (22, 12, 34), (int(dora_x - sh_w * 0.5), int(char_ground_y - sh_h * 0.5), sh_w, sh_h))

    # Fox companion (subtle prowl/idle bob) & Dora (animated idle-running)
    game._draw_fox_character(
        surf, fox_x, char_ground_y - fox_bob, "run", fox_frame, sx, sy, game.gfx.mode, scale_mult=char_scale,
    )
    game._draw_player_character(
        surf, dora_x, char_ground_y, "RUN", dora_frame, sx, sy, game.gfx.mode, scale_mult=char_scale,
    )

    # --- Safe Footer Pill (measured first so buttons never collide with footer!) ---
    g = game.settings_mgr.saved["graphics"]
    skin_lbl = (
        game.sprites.mc_skins.get_skin_label(g.get("mc_skin", "dora_mc"))
        if g.get("player_model") == "minecraft"
        else "Dora"
    )
    if game.gfx.mode == "retro8":
        foot_txt = f"BEST {game.save_sys.high_score} | RETRO8 | {skin_lbl[:10]} | V{settings.GAME_VERSION}"
    else:
        foot_txt = (
            f"Best Score: {game.save_sys.high_score}   |   "
            f"Mode: {settings.GRAPHICS_MODES[game.gfx.mode]['label']}   |   "
            f"Skin: {skin_lbl}   |   v{settings.GAME_VERSION}"
        )
    foot_pad_y = max(4, int(rh * 0.012))
    foot_margin_b = max(6, int(rh * 0.022))
    foot_f = ui._get_hud_font(max(7, int(min(13, max(7, rh * 0.024)) * 1.15)), theme.pixel_font)
    foot_surf = ui.fit_text(foot_f, foot_txt, rw - max(24, int(rw * 0.08)), theme.antialias, (238, 226, 255))
    pill_w = min(rw - 12, foot_surf.get_width() + max(16, int(rw * 0.03)))
    pill_h = foot_surf.get_height() + foot_pad_y * 2
    pill_rect = pygame.Rect((rw - pill_w) // 2, rh - foot_margin_b - pill_h, pill_w, pill_h)
    surf.blit(_get_pill_bg(pill_rect.size, max(3, pill_h // 2)), pill_rect.topleft)
    pygame.draw.rect(surf, (176, 134, 224), pill_rect, 1, border_radius=max(3, pill_h // 2))
    surf.blit(foot_surf, foot_surf.get_rect(center=pill_rect.center))

    # --- 6 Main Menu Buttons (evenly fitted between subtitle & footer) ---
    labels = ["Play", "Skins", "Stage Select", "How to Play", "Settings", "Quit"]
    avail_top = sub_y + font_sm.get_height() // 2 + max(8, int(rh * 0.032))
    avail_bot = pill_rect.top - max(8, int(rh * 0.03))
    avail_h = max(84, avail_bot - avail_top)
    gap = max(4, min(14, int(avail_h * 0.045)))
    btn_h = max(14, min(int(rh * 0.072), (avail_h - gap * (len(labels) - 1)) // len(labels)))
    total_h = btn_h * len(labels) + gap * (len(labels) - 1)
    start_y = avail_top + max(0, (avail_h - total_h) // 2)

    hover_list = getattr(game, "menu_hover_t", [0.0] * len(labels))
    pressed_idx = getattr(game, "menu_pressed_idx", -1)
    btn_f = ui._get_hud_font(max(7, int(btn_h * 0.50)), theme.pixel_font)
    game._btn_rects = []
    radius = 0 if game.gfx.mode == "retro8" else max(4, min(10, btn_h // 3))

    for i, label in enumerate(labels):
        ht = hover_list[i] if i < len(hover_list) else (1.0 if i == game.menu_idx else 0.0)
        is_sel = i == game.menu_idx
        is_pressed = i == pressed_idx
        # Smooth hover width boost & gentle pressed sink
        expand = int(round(ht * max(2, rw * 0.010)))
        sink = max(1, btn_h // 14) if is_pressed else 0
        slide_off = int((1.0 - min(1.0, enter_ease * 1.15 - i * 0.04)) * 14 * sx) if not reduced else 0
        base_r = pygame.Rect(rw // 2 - btn_w // 2, start_y + i * (btn_h + gap), btn_w, btn_h)
        draw_r = base_r.inflate(expand * 2, int(round(ht * 2)))
        draw_r.y += sink
        draw_r.x += slide_off if (i % 2 == 0) else -slide_off

        # Quantize alpha tint slightly so _BTN_BG_CACHE stays hot during hover animations
        bg_c = (
            ((int(44 + ht * 46) // 4) * 4) if not is_pressed else 34,
            ((int(28 + ht * 32) // 4) * 4) if not is_pressed else 22,
            ((int(74 + ht * 48) // 4) * 4) if not is_pressed else 58,
            222,
        )
        surf.blit(_get_btn_bg(draw_r.size, bg_c, radius), draw_r.topleft)

        # Golden border on selected/hover, soft lavender on idle
        bdr_col = theme.accent if is_sel else (154, 126, 204)
        pygame.draw.rect(surf, bdr_col, draw_r, 2 if is_sel else 1, border_radius=radius)
        if is_sel and not is_pressed:
            # Subtle top highlight sheen inside active button
            pygame.draw.line(
                surf, (255, 240, 178),
                (draw_r.left + radius + 2, draw_r.top + 2),
                (draw_r.right - radius - 2, draw_r.top + 2), 1,
            )
        txt_col = theme.accent if is_sel else (246, 242, 255)
        lbl = ui.fit_text(btn_f, label, draw_r.width - 14, theme.antialias, txt_col)
        surf.blit(lbl, lbl.get_rect(center=draw_r.center))
        game._btn_rects.append(draw_r)


def draw_skins_menu(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
    rw, rh = surf.get_size()
    sx, sy = game.gfx.get_scales((rw, rh))
    surf.blit(_get_veil((rw, rh), 100), (0, 0))
    panel = pygame.Rect(int(rw * 0.08), int(rh * 0.08), int(rw * 0.84), int(rh * 0.84))
    ui.draw_panel(surf, panel, theme)
    _draw_outlined_text(
        surf, font_md, "CHARACTER & SKINS", (rw // 2, panel.top + max(14, int(panel.height * 0.09))),
        panel.width - 24, theme.antialias, theme.accent, (24, 12, 42), 1,
    )

    stage_box = pygame.Rect(panel.left + max(10, int(panel.width * 0.03)), int(rh * 0.23), int(panel.width * 0.36), int(panel.height * 0.62))
    pygame.draw.rect(surf, (30, 20, 52), stage_box, border_radius=theme.radius)
    pygame.draw.rect(surf, theme.accent, stage_box, 2, border_radius=theme.radius)
    ped_y = stage_box.bottom - max(18, int(stage_box.height * 0.19))
    pygame.draw.ellipse(
        surf, (84, 52, 118),
        (stage_box.centerx - int(stage_box.width * 0.34), ped_y - 4, int(stage_box.width * 0.68), max(6, int(11 * sy))),
    )
    pygame.draw.ellipse(
        surf, (196, 152, 232),
        (stage_box.centerx - int(stage_box.width * 0.34), ped_y - 4, int(stage_box.width * 0.68), max(6, int(11 * sy))), 1,
    )
    game._draw_player_character(
        surf, stage_box.centerx, ped_y, "RUN", int(game.bg.anim_time * 10) % 6,
        sx, sy, game.gfx.mode, scale_mult=min(1.8, max(1.1, stage_box.height / max(1, 95 * sy))),
    )

    choices = skin_choices(game)
    c_idx = current_skin_choice_idx(game, choices)
    cid, clabel = choices[c_idx]
    g = game.settings_mgr.saved["graphics"]
    if cid == "dora":
        badge = "SELECTED | Native Dora"
    else:
        parts = game.sprites.mc_skins.get_parts(cid, arm_model=g.get("mc_arm_model", "auto"))
        badge = f"SELECTED | {'64x32' if parts.is_legacy else '64x64'} {parts.arm_model.title()}"
    bs = ui.fit_text(font_sm, badge, stage_box.width - 10, theme.antialias, theme.accent)
    surf.blit(bs, bs.get_rect(midbottom=(stage_box.centerx, stage_box.bottom - 5)))

    rx = stage_box.right + max(10, int(panel.width * 0.03))
    rw_ctrl = panel.right - rx - max(10, int(panel.width * 0.03))
    row_h = max(18, int(panel.height * 0.125))
    gap = max(6, int(panel.height * 0.038))
    ry = stage_box.top + max(4, int(stage_box.height * 0.04))
    rows = [
        f"<  {clabel}  >",
        f"MC Overlay: {'ON' if g.get('mc_overlay', True) else 'OFF'}",
        f"MC Arms: {g.get('mc_arm_model', 'auto').title()}",
        "Equip & Back",
    ]
    game._skin_btn_rects = []
    for i, text in enumerate(rows):
        rr = pygame.Rect(rx, ry + i * (row_h + gap), rw_ctrl, row_h)
        sel = i == game.skins_row
        pygame.draw.rect(surf, theme.btn_hover if sel else theme.btn_bg, rr, border_radius=theme.radius)
        pygame.draw.rect(surf, theme.accent if sel else theme.border, rr, 2 if sel else 1, border_radius=theme.radius)
        lbl = ui.fit_text(font_sm, text, rr.width - 12, theme.antialias, theme.accent if sel else theme.text)
        surf.blit(lbl, lbl.get_rect(center=rr.center))
        game._skin_btn_rects.append(rr)

    hint = ui.fit_text(font_sm, "Drop custom 64x64 PNG skins into assets/skins/", panel.width - 20, theme.antialias, theme.muted)
    surf.blit(hint, hint.get_rect(midbottom=(rw // 2, panel.bottom - 6)))


def draw_stage_select(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
    rw, rh = surf.get_size()
    surf.blit(_get_veil((rw, rh), 100), (0, 0))
    panel = pygame.Rect(int(rw * 0.10), int(rh * 0.07), int(rw * 0.80), int(rh * 0.86))
    ui.draw_panel(surf, panel, theme)
    _draw_outlined_text(
        surf, font_md, f"STAGE SELECT ({len(game.save_sys.unlocked_stages)}/{len(STAGES)} UNLOCKED)",
        (rw // 2, panel.top + max(14, int(panel.height * 0.085))),
        panel.width - 24, theme.antialias, theme.accent, (24, 12, 42), 1,
    )

    entries = _stage_select_entries(game)
    bw = panel.width - 36
    bh = max(16, int(rh * 0.082))
    gap = max(3, int(rh * 0.016))
    start_y = int(rh * 0.21)
    avail_h = max(bh + 2, panel.bottom - start_y - max(18, int(rh * 0.055)))
    max_vis = max(1, avail_h // (bh + gap))
    if not hasattr(game, "_stage_scroll"):
        game._stage_scroll = 0
    if game.stage_sel_idx < game._stage_scroll:
        game._stage_scroll = game.stage_sel_idx
    elif game.stage_sel_idx >= game._stage_scroll + max_vis:
        game._stage_scroll = game.stage_sel_idx - max_vis + 1
    max_scroll = max(0, len(entries) - max_vis)
    game._stage_scroll = max(0, min(game._stage_scroll, max_scroll))
    game._btn_rects = []
    game._stage_visible_indices = list(range(game._stage_scroll, min(len(entries), game._stage_scroll + max_vis)))

    for draw_i, idx in enumerate(game._stage_visible_indices):
        st_obj, is_unlocked, _st_i = entries[idx]
        r = pygame.Rect(panel.left + 14, start_y + draw_i * (bh + gap), bw, bh)
        sel = idx == game.stage_sel_idx
        bg_c = theme.btn_hover if (sel and is_unlocked) else ((28, 22, 42) if not is_unlocked else theme.btn_bg)
        pygame.draw.rect(surf, bg_c, r, border_radius=theme.radius)
        bdr_c = theme.accent if sel else ((96, 82, 118) if not is_unlocked else theme.border)
        pygame.draw.rect(surf, bdr_c, r, 2 if sel else 1, border_radius=theme.radius)
        if st_obj is not None:
            pw = max(18, int(bh * 1.45))
            ph = max(10, r.height - 6)
            preview_rect = pygame.Rect(r.left + 4, r.top + 3, pw, ph)
            preview = _get_stage_preview(st_obj, pw, ph, locked=not is_unlocked)
            surf.blit(preview, preview_rect.topleft)
            pygame.draw.rect(surf, st_obj.accent_color if is_unlocked else (90, 82, 108), preview_rect, 1)
            label = f"{st_obj.index + 1}. {st_obj.name}" if is_unlocked else f"{st_obj.index + 1}. {st_obj.name}  [LOCKED - {st_obj.unlock_m}m]"
            txt_c = (theme.accent if sel else theme.text) if is_unlocked else (152, 140, 170)
            max_tx = r.right - preview_rect.right - (30 if not is_unlocked else 14)
            lbl = ui.fit_text(font_sm, label, max_tx, theme.antialias, txt_c)
            surf.blit(lbl, (preview_rect.right + 10, r.centery - lbl.get_height() // 2))
            if not is_unlocked:
                _draw_lock_icon(surf, r.right - max(12, bh // 2), r.centery, max(8, bh // 3), (186, 168, 212))
        else:
            lbl = ui.fit_text(font_sm, "Back to Menu", r.width - 12, theme.antialias, theme.accent if sel else theme.text)
            surf.blit(lbl, lbl.get_rect(center=r.center))
        game._btn_rects.append(r)

    if len(entries) > max_vis:
        track = pygame.Rect(panel.right - 12, start_y, 4, avail_h)
        pygame.draw.rect(surf, theme.btn_bg, track)
        th = max(8, int(avail_h * max_vis / len(entries)))
        ty = start_y + int((avail_h - th) * (game._stage_scroll / max(1, max_scroll)))
        pygame.draw.rect(surf, theme.accent, pygame.Rect(track.left, ty, 4, th))

    foot = game.status_banner if game.status_banner_timer > 0.0 and game.status_banner else "Select an unlocked biome or press ESC"
    fs = ui.fit_text(font_sm, foot, panel.width - 20, theme.antialias, theme.accent if game.status_banner_timer > 0 else theme.muted)
    surf.blit(fs, fs.get_rect(midbottom=(rw // 2, panel.bottom - 5)))


def draw_how_to(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
    rw, rh = surf.get_size()
    surf.blit(_get_veil((rw, rh), 100), (0, 0))
    panel = pygame.Rect(int(rw * 0.07), int(rh * 0.07), int(rw * 0.86), int(rh * 0.86))
    ui.draw_panel(surf, panel, theme)
    _draw_outlined_text(
        surf, font_md, "HOW TO PLAY", (rw // 2, panel.top + max(14, int(panel.height * 0.085))),
        panel.width - 24, theme.antialias, theme.accent, (24, 12, 42), 1,
    )

    # Controls column with real bound keycaps
    controls = [
        (game.input_mgr.get_key_name("jump"), "Jump obstacles"),
        (game.input_mgr.get_key_name("slide"), "Slide under branches"),
        (f"{game.input_mgr.get_key_name('left')}/{game.input_mgr.get_key_name('right')}", "Switch lane"),
        (game.input_mgr.get_key_name("boost"), "Turbo Boost (20 coins)"),
        (game.input_mgr.get_key_name("pause"), "Pause game"),
        (game.input_mgr.get_key_name("restart"), "Quick restart"),
    ]
    top_y = int(rh * 0.22)
    row_step = max(14, int(panel.height * 0.095))
    left_x = panel.left + max(12, int(panel.width * 0.04))
    col_w = int(panel.width * 0.44)
    key_f = ui._get_hud_font(max(7, int(row_step * 0.48)), theme.pixel_font)
    for i, (k_txt, desc) in enumerate(controls):
        cy = top_y + i * row_step
        kw = max(24, int(col_w * 0.28))
        kh = max(12, int(row_step * 0.72))
        kr = pygame.Rect(left_x, cy, kw, kh)
        pygame.draw.rect(surf, (46, 32, 76), kr, border_radius=max(2, theme.radius // 2))
        pygame.draw.rect(surf, theme.accent, kr, 1, border_radius=max(2, theme.radius // 2))
        kl = ui.fit_text(key_f, k_txt, kr.width - 4, theme.antialias, theme.accent)
        surf.blit(kl, kl.get_rect(center=kr.center))
        dl = ui.fit_text(key_f, desc, col_w - kw - 10, theme.antialias, theme.text)
        surf.blit(dl, (kr.right + 8, kr.centery - dl.get_height() // 2))

    # Right column: textured power-up icons legend
    rx = panel.left + int(panel.width * 0.53)
    rc_w = panel.right - rx - max(10, int(panel.width * 0.04))
    for i, kind in enumerate(settings.POWERUP_TYPES):
        cy = top_y + i * row_step + max(6, int(row_step * 0.36))
        rad = max(5, int(row_step * 0.30))
        game.powerups.draw_icon(surf, kind, rx + rad + 2, cy, rad, mode=game.gfx.mode, loader=game.sprites)
        label = f"{settings.POWERUP_DEFS[kind]['label']}"
        pl = ui.fit_text(key_f, label, rc_w - rad * 2 - 12, theme.antialias, settings.POWERUP_DEFS[kind]["color"])
        surf.blit(pl, (rx + rad * 2 + 10, cy - pl.get_height() // 2))

    hint_txt = "20 coins = Boost (kept) | ENTER/Click" if game.gfx.mode == "retro8" else "20 coins charge Special Boost (coins are NEVER spent)  |  ENTER/Click to return"
    hint = ui.fit_text(font_sm, hint_txt, panel.width - 20, theme.antialias, theme.muted)
    surf.blit(hint, hint.get_rect(midbottom=(rw // 2, panel.bottom - 6)))


def draw_stage_intro(game: Game, surf: pygame.Surface, stage, font_md, sx: float, sy: float) -> None:
    """Floating transparent biome intro title (no dark box underneath the text!)."""
    rw, rh = surf.get_size()
    dur = max(0.01, game.stage_intro_duration)
    t = 1.0 - max(0.0, game.stage_intro_timer / dur)
    slide_in = min(1.0, t / 0.22)
    fade_out = 1.0 if t < 0.70 else max(0.0, 1.0 - (t - 0.70) / 0.30)
    alpha = int(255 * fade_out)
    if alpha <= 2:
        return
    eased = slide_in * (2.0 - slide_in)
    cx = int(-rw * 0.35 + (rw * 0.85) * eased)
    cy = int(rh * 0.21)
    aa = game.gfx.mode == "modern"
    title = f"Biome {stage.index + 1}/{len(STAGES)}: {stage.name}" + (f" (Loop {game.loop_count})" if game.loop_count else "")
    ts = ui.fit_text(font_md, title, int(rw * 0.82), aa, stage.accent_color)
    if alpha < 255:
        ts = ts.copy()
        ts.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
    surf.blit(ts, ts.get_rect(center=(cx, cy)))
    if stage.subtitle:
        sub_f = game.fonts.get(game.gfx.mode, max(8, int(8.5 * sy)))
        ss = ui.fit_text(sub_f, stage.subtitle, int(rw * 0.72), aa, (242, 246, 252))
        if alpha < 255:
            ss = ss.copy()
            ss.fill((255, 255, 255, int(235 * fade_out)), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(ss, ss.get_rect(midtop=(cx, cy + ts.get_height() // 2 + max(2, int(2 * sy)))))


def draw_pause(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
    rw, rh = surf.get_size()
    surf.blit(_get_veil((rw, rh), 96), (0, 0))
    ui.draw_panel(surf, pygame.Rect(int(rw * 0.24), int(rh * 0.14), int(rw * 0.52), int(rh * 0.72)), theme)
    _draw_outlined_text(
        surf, font_md, "PAUSED", (rw // 2, int(rh * 0.24)), int(rw * 0.44), theme.antialias, theme.accent, (24, 12, 42), 1
    )
    labels = ["Resume", "Restart", "Settings", "Main Menu"]
    bw, bh, gap = int(rw * 0.34), max(16, int(rh * 0.085)), max(4, int(rh * 0.025))
    game._btn_rects = ui.draw_button_list(surf, labels, game.pause_idx, rw // 2, int(rh * 0.33), bw, bh, gap, font_sm, theme)
    hint = ui.fit_text(font_sm, game.input_mgr.get_inline_hint(), int(rw * 0.48), theme.antialias, theme.muted)
    surf.blit(hint, hint.get_rect(center=(rw // 2, int(rh * 0.80))))


def draw_game_over(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md, font_lg, dist_m: int) -> None:
    rw, rh = surf.get_size()
    surf.blit(_get_veil((rw, rh), 110), (0, 0))
    ui.draw_panel(surf, pygame.Rect(int(rw * 0.18), int(rh * 0.12), int(rw * 0.64), int(rh * 0.76)), theme)
    _draw_outlined_text(
        surf, font_lg, "GAME OVER", (rw // 2, int(rh * 0.22)), int(rw * 0.56), theme.antialias, settings.COLOR_DANGER_HIGH, (24, 10, 18), 2
    )
    if game.new_record:
        _draw_outlined_text(
            surf, font_md, "NEW RECORD!", (rw // 2, int(rh * 0.32)), int(rw * 0.52), theme.antialias, theme.accent, (24, 12, 42), 1
        )
    k = game.game_over_timer
    stats = [
        f"Score: {int(game.score * k)}   Best: {game.high_score}",
        f"Distance: {int(dist_m * k)}m   Coins: {int(game.coins_this_run * k)}",
    ]
    y = int(rh * 0.43)
    for line in stats:
        s = ui.fit_text(font_sm, line, int(rw * 0.58), theme.antialias, theme.text)
        surf.blit(s, s.get_rect(center=(rw // 2, y)))
        y += max(14, int(rh * 0.09))
    bw, bh, gap = int(rw * 0.34), max(16, int(rh * 0.09)), max(6, int(rh * 0.03))
    game._btn_rects = ui.draw_button_list(surf, ["Restart", "Main Menu"], game.gameover_idx, rw // 2, int(rh * 0.62), bw, bh, gap, font_sm, theme)
