"""Settings menu schema, adjustment logic, footer actions, and renderer."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Tuple

import pygame

from dora import settings, ui
from dora.keybinding_manager import ACTION_LABELS, ACTIONS

if TYPE_CHECKING:
    from dora.game import Game

SETTINGS_TABS = ("Graphics", "Controls", "Audio", "Gameplay", "Display", "Access")


def build_settings_rows(game: Game) -> List[Tuple[str, str, str, Any]]:
    """Return (label, display_value, kind, key_info) for the active settings tab."""
    w = game.settings_mgr.working
    tab = SETTINGS_TABS[game.settings_tab]
    if tab == "Graphics":
        g = w["graphics"]
        skin_ids = game.sprites.mc_skins.list_skin_ids()
        cur_skin = g.get("mc_skin", "dora_mc")
        if cur_skin not in skin_ids:
            cur_skin = skin_ids[0]
        return [
            ("Mode", settings.GRAPHICS_MODES[g["mode"]]["label"], "cycle", ("graphics", "mode", ["retro8", "classic16", "modern"])),
            ("Player Model", "Minecraft" if g.get("player_model") == "minecraft" else "Dora", "cycle", ("graphics", "player_model", ["dora", "minecraft"])),
            ("MC Skin", game.sprites.mc_skins.get_skin_label(cur_skin), "cycle", ("graphics", "mc_skin", skin_ids)),
            ("MC Overlay", "ON" if g.get("mc_overlay", True) else "OFF", "bool", ("graphics", "mc_overlay")),
            ("MC Arms", g.get("mc_arm_model", "auto").title(), "cycle", ("graphics", "mc_arm_model", ["auto", "classic", "slim"])),
            ("CRT Scanlines", "ON" if g["crt"] else "OFF", "bool", ("graphics", "crt")),
            ("Scanline Int.", f"{g['scanline_intensity']}%", "slider", ("graphics", "scanline_intensity", 0, 100, 5)),
            ("CRT Flicker", "ON" if g["flicker"] else "OFF", "bool", ("graphics", "flicker")),
            ("Pixel Perfect", "ON" if g["pixel_perfect"] else "OFF", "bool", ("graphics", "pixel_perfect")),
            ("Particles", "ON" if g["particles"] else "OFF", "bool", ("graphics", "particles")),
            ("Screen Shake", "ON" if g["screen_shake"] else "OFF", "bool", ("graphics", "screen_shake")),
        ]
    if tab == "Controls":
        kb = game.settings_mgr.working_keybindings
        rows: List[Tuple[str, str, str, Any]] = [
            ("Layout", kb.layout.upper(), "kb_layout", None),
        ]
        for action in ACTIONS:
            val = "Press key..." if kb.listening_action == action else kb.get_key_name(action)
            rows.append((ACTION_LABELS[action], val, "kb_bind", action))
        rows.append(("Restore Defaults", "RESET KEYS", "kb_reset", None))
        return rows
    if tab == "Audio":
        a = w["audio"]
        return [
            ("Status", game.audio.status_message, "info", None),
            ("Master Vol", f"{a['master']}%", "slider", ("audio", "master", 0, 100, 5)),
            ("Music Vol", f"{a['music']}%", "slider", ("audio", "music", 0, 100, 5)),
            ("SFX Vol", f"{a['sfx']}%", "slider", ("audio", "sfx", 0, 100, 5)),
            ("Mute All", "ON" if a["mute"] else "OFF", "bool", ("audio", "mute")),
            ("BG Music", "ON" if a["bg_music"] else "OFF", "bool", ("audio", "bg_music")),
            ("Env Sounds", "ON" if a["env_sounds"] else "OFF", "bool", ("audio", "env_sounds")),
            ("Fox Sounds", "ON" if a["fox_sounds"] else "OFF", "bool", ("audio", "fox_sounds")),
            ("UI Sounds", "ON" if a["ui_sounds"] else "OFF", "bool", ("audio", "ui_sounds")),
        ]
    if tab == "Gameplay":
        gp = w["gameplay"]
        return [
            ("Difficulty", gp["difficulty"].title(), "cycle", ("gameplay", "difficulty", ["easy", "normal", "hard"])),
            ("Game Speed", gp["game_speed"].title(), "cycle", ("gameplay", "game_speed", ["slow", "normal", "fast"])),
            ("Auto-Pause", "ON" if gp["auto_pause"] else "OFF", "bool", ("gameplay", "auto_pause")),
            ("Show FPS", "ON" if gp["show_fps"] else "OFF", "bool", ("gameplay", "show_fps")),
            ("Show Distance", "ON" if gp["show_distance"] else "OFF", "bool", ("gameplay", "show_distance")),
            ("Show Fox Meter", "ON" if gp["show_fox_meter"] else "OFF", "bool", ("gameplay", "show_fox_meter")),
            ("Tutorial Hints", "ON" if gp["tutorial_hints"] else "OFF", "bool", ("gameplay", "tutorial_hints")),
        ]
    if tab == "Display":
        d = w["display"]
        res_list = [list(r) for r in game.display_mgr.supported_resolutions]
        cur_res = d["resolution"]
        if cur_res not in res_list:
            res_list.insert(0, cur_res)
        return [
            ("Fullscreen", "ON" if d["fullscreen"] else "OFF", "bool", ("display", "fullscreen")),
            ("Resolution", f"{cur_res[0]}x{cur_res[1]}", "cycle", ("display", "resolution", res_list)),
            ("FPS Limit", "Unlimited" if d["fps_limit"] == 0 else str(d["fps_limit"]), "cycle", ("display", "fps_limit", [30, 60, 120, 0])),
            ("Brightness", f"{d['brightness']}%", "slider", ("display", "brightness", 50, 150, 5)),
            ("UI Scale", f"{d['ui_scale']}x", "cycle", ("display", "ui_scale", [1.0, 1.5, 2.0])),
            ("Pixel Perfect", "ON" if d["pixel_perfect"] else "OFF", "bool", ("display", "pixel_perfect")),
        ]
    acc = w["accessibility"]
    return [
        ("Reduced Motion", "ON" if acc["reduced_motion"] else "OFF", "bool", ("accessibility", "reduced_motion")),
        ("High Contrast", "ON" if acc["high_contrast"] else "OFF", "bool", ("accessibility", "high_contrast")),
        ("Larger Text", "ON" if acc["large_text"] else "OFF", "bool", ("accessibility", "large_text")),
        ("Disable Shake", "ON" if acc["disable_shake"] else "OFF", "bool", ("accessibility", "disable_shake")),
        ("Visual Sounds", "ON" if acc["visual_sound_indicators"] else "OFF", "bool", ("accessibility", "visual_sound_indicators")),
    ]


def adjust_setting(game: Game, row: Tuple[str, str, str, Any], direction: int = 1) -> None:
    """Apply a user toggle, cycle, slider step, or keybinding action to the working settings."""
    _label, _val, kind, info = row
    w = game.settings_mgr.working
    if kind == "bool":
        sec, key = info
        w[sec][key] = not w[sec][key]
        if sec == "audio":
            game.audio.apply_settings(w["audio"])
    elif kind == "cycle":
        sec, key, opts = info
        cur = w[sec][key]
        idx = opts.index(cur) if cur in opts else 0
        w[sec][key] = opts[(idx + direction) % len(opts)]
    elif kind == "slider":
        sec, key, lo, hi, step = info
        w[sec][key] = max(lo, min(hi, w[sec][key] + direction * step))
        if sec == "audio":
            game.audio.apply_settings(w["audio"])
    elif kind == "kb_layout":
        kb = game.settings_mgr.working_keybindings
        kb.set_layout("arrows" if kb.layout == "wasd" else "wasd")
        game._show_status(f"Layout: {kb.layout.upper()} (press Apply)")
    elif kind == "kb_bind":
        game.settings_mgr.working_keybindings.start_listening(info)
    elif kind == "kb_reset":
        game.settings_mgr.working_keybindings.restore_defaults()
        game._show_status("Keybindings reset to WASD (press Apply)")
    game.audio.play_sfx("ui_click", "ui")


def activate_settings_footer(game: Game, idx: int) -> None:
    """Handle Apply (0), Cancel/Back (1), and Reset Defaults (2) buttons."""
    if idx == 0:  # Apply
        game.settings_mgr.apply()
        game._apply_live_settings(resize_display=True)
        game._show_status("Settings applied!")
    elif idx == 1:  # Cancel
        game.settings_mgr.cancel()
        game.audio.apply_settings(game.settings_mgr.saved["audio"])
        game._set_state(game.return_state)
    elif idx == 2:  # Reset defaults (keeps save.json intact!)
        game.settings_mgr.reset_defaults()
        game._apply_live_settings(resize_display=True)
        game._show_status("Settings reset (progress kept).")


def draw_settings(game: Game, surf: pygame.Surface, theme: ui.UITheme, font_sm, font_md) -> None:
    """Render the tabbed, scrollable settings screen and record hitboxes on game."""
    rw, rh = surf.get_size()
    panel = pygame.Rect(int(rw * 0.06), int(rh * 0.06), int(rw * 0.88), int(rh * 0.88))
    ui.draw_panel(surf, panel, theme)
    title = "SETTINGS" + ("  *Unsaved*" if game.settings_mgr.is_dirty() else "")
    ts = font_md.render(title, theme.antialias, theme.accent if game.settings_mgr.is_dirty() else theme.text)
    surf.blit(ts, ts.get_rect(midtop=(rw // 2, panel.top + 6)))

    # Tabs
    tw = panel.width // len(SETTINGS_TABS) - 4
    th = max(14, int(rh * 0.07))
    ty = panel.top + font_md.get_height() + 10
    for i, name in enumerate(SETTINGS_TABS):
        tr = pygame.Rect(panel.left + 8 + i * (tw + 3), ty, tw, th)
        sel = i == game.settings_tab
        pygame.draw.rect(surf, theme.btn_hover if sel else theme.btn_bg, tr, border_radius=theme.radius)
        pygame.draw.rect(surf, theme.accent if sel else theme.border, tr, 1, border_radius=theme.radius)
        lbl = ui.fit_text(font_sm, name, tr.width - 6, theme.antialias, theme.accent if sel else theme.text)
        surf.blit(lbl, lbl.get_rect(center=tr.center))
        game._tab_rects.append(tr)

    # Scrollable rows so Graphics/Audio always fit cleanly even at 320x180
    rows = build_settings_rows(game)
    if game.settings_row >= len(rows):
        game.settings_row = max(0, len(rows) - 1)
    ry = ty + th + 6
    fh = max(16, int(rh * 0.075))
    fy = panel.bottom - fh - 8
    avail_h = max(16, fy - ry - 8)
    row_step_pref = max(13, int(rh * 0.068))
    max_vis = max(1, avail_h // (row_step_pref + 2))
    if game.settings_row < game.settings_scroll:
        game.settings_scroll = game.settings_row
    elif game.settings_row >= game.settings_scroll + max_vis:
        game.settings_scroll = game.settings_row - max_vis + 1
    max_scroll = max(0, len(rows) - max_vis)
    game.settings_scroll = max(0, min(game.settings_scroll, max_scroll))
    vis_end = min(len(rows), game.settings_scroll + max_vis)
    vis_count = max(1, vis_end - game.settings_scroll)
    rh_item = max(11, min(row_step_pref, (avail_h // vis_count) - 2))
    game._visible_row_indices = list(range(game.settings_scroll, vis_end))
    for draw_i, row_idx in enumerate(game._visible_row_indices):
        label, val, kind, info = rows[row_idx]
        rr = pygame.Rect(panel.left + 12, ry + draw_i * (rh_item + 2), panel.width - 28, rh_item)
        sel = row_idx == game.settings_row
        if sel:
            pygame.draw.rect(surf, theme.btn_hover, rr, border_radius=theme.radius)
            pygame.draw.rect(surf, theme.accent, rr, 1, border_radius=theme.radius)
        val_txt = f"< {val} >" if kind in ("cycle", "slider") else val
        val_col = theme.accent if sel else ((96, 224, 148) if (kind == "bool" and val == "ON") else theme.muted)
        v_s = ui.fit_text(font_sm, val_txt, int(rr.width * 0.42), theme.antialias, val_col)
        # Visual progress bar for volume / brightness / scanline sliders
        bar_reserve = 0
        if kind == "slider" and rr.width >= 260:
            sec, key, lo, hi, _step = info
            cur_v = game.settings_mgr.working[sec][key]
            ratio = max(0.0, min(1.0, (cur_v - lo) / max(1, hi - lo)))
            bw_s = max(40, int(rr.width * 0.16))
            bh_s = max(5, int(rr.height * 0.34))
            bx_s = rr.right - v_s.get_width() - bw_s - 14
            by_s = rr.centery - bh_s // 2
            pygame.draw.rect(surf, (24, 28, 44), (bx_s, by_s, bw_s, bh_s), border_radius=2)
            if ratio > 0:
                pygame.draw.rect(surf, theme.accent if sel else theme.border, (bx_s, by_s, int(bw_s * ratio), bh_s), border_radius=2)
            bar_reserve = bw_s + 10
        l_s = ui.fit_text(font_sm, label, max(24, rr.width - v_s.get_width() - bar_reserve - 20), theme.antialias, theme.text)
        surf.blit(l_s, (rr.left + 6, rr.centery - l_s.get_height() // 2))
        surf.blit(v_s, (rr.right - v_s.get_width() - 6, rr.centery - v_s.get_height() // 2))
        game._row_rects.append(rr)

    # Scrollbar indicator when rows exceed viewport
    if len(rows) > max_vis:
        track = pygame.Rect(panel.right - 12, ry, 4, avail_h)
        pygame.draw.rect(surf, theme.btn_bg, track)
        thumb_h = max(8, int(avail_h * max_vis / len(rows)))
        thumb_y = ry + int((avail_h - thumb_h) * (game.settings_scroll / max(1, max_scroll)))
        pygame.draw.rect(surf, theme.accent, pygame.Rect(track.left, thumb_y, 4, thumb_h))

    # Footer: Apply / Cancel(Back) / Reset
    fw = panel.width // 3 - 12
    mid_lbl = "Cancel" if game.settings_mgr.is_dirty() else "Back"
    for i, flbl in enumerate(("Apply", mid_lbl, "Reset")):
        fr = pygame.Rect(panel.left + 10 + i * (fw + 8), fy, fw, fh)
        pygame.draw.rect(surf, theme.btn_bg, fr, border_radius=theme.radius)
        pygame.draw.rect(surf, theme.accent if i == 0 else theme.border, fr, 1, border_radius=theme.radius)
        t = font_sm.render(flbl, theme.antialias, theme.text)
        surf.blit(t, t.get_rect(center=fr.center))
        game._footer_rects.append(fr)

    if game.status_banner_timer > 0.0 and game.status_banner:
        msg = ui.fit_text(font_sm, game.status_banner, panel.width - 24, theme.antialias, theme.accent)
        surf.blit(msg, msg.get_rect(midbottom=(rw // 2, fy - 3)))
