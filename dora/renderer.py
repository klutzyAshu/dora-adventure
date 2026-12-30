"""World entity, character, HUD, overlay, and frame rendering helpers."""
from __future__ import annotations

import random
from typing import TYPE_CHECKING

import pygame

from dora import menus, settings, settings_menu, ui
from dora.sprites import obstacles_art, procedural
from dora.stages import STAGES, get_stage

if TYPE_CHECKING:
    from dora.game import Game

_DARK_BIOMES = {"swamp", "midnight", "nether", "lush_caves", "the_end"}
_VIGNETTE_CACHE: dict[tuple[int, int, str, int], pygame.Surface] = {}


def _get_vignette(size: tuple[int, int], biome_kind: str, level: int) -> pygame.Surface:
    """Cached soft radial edge vignette (deeper in scary biomes or high fox danger)."""
    key = (size[0], size[1], biome_kind, level)
    cached = _VIGNETTE_CACHE.get(key)
    if cached is not None:
        return cached
    lw, lh = 160, 90
    small = pygame.Surface((lw, lh), pygame.SRCALPHA)
    tint = (42, 4, 12) if biome_kind == "danger" else (6, 8, 18)
    max_a = min(155, 34 + level * 26)
    cx, cy = lw * 0.5, lh * 0.52
    for y in range(lh):
        dy = (y - cy) / (lh * 0.52)
        for x in range(lw):
            dx = (x - cx) / (lw * 0.56)
            d = (dx * dx + dy * dy) ** 0.5
            if d > 0.62:
                t = min(1.0, (d - 0.62) / 0.65)
                small.set_at((x, y), (*tint, int(max_a * t * t)))
    surf = pygame.transform.smoothscale(small, size)
    if len(_VIGNETTE_CACHE) < 32:
        _VIGNETTE_CACHE[key] = surf
    return surf


def draw_player_character(
    game: Game,
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    sx: float,
    sy: float,
    mode: str,
    flash: bool = False,
    scale_mult: float = 1.0,
) -> None:
    """Draw Dora or active Minecraft skin scaled to the current graphics mode."""
    g = game.settings_mgr.saved["graphics"]
    avg_s = (sx + sy) * 0.5 * scale_mult
    if g.get("player_model") == "minecraft":
        game.sprites.mc_skins.draw_player(
            surf, x, bottom_y,
            skin_id=g.get("mc_skin", "dora_mc"),
            arm_model=g.get("mc_arm_model", "auto"),
            state=state, frame_idx=frame_idx,
            scale=avg_s,
            show_overlay=bool(g.get("mc_overlay", True)),
            hit_flash=flash,
        )
        return
    if mode == "modern":
        procedural.draw_modern_dora(surf, x, bottom_y, state, frame_idx, avg_s, flash)
    elif mode == "classic16":
        d_spr = game.sprites.get_classic16_dora_frame(state, frame_idx, flash)
        ds_scale = avg_s / 1.48
        ds = pygame.transform.scale(
            d_spr,
            (max(1, int(round(d_spr.get_width() * ds_scale))), max(1, int(round(d_spr.get_height() * ds_scale)))),
        )
        foot_off = int(round(3.0 * ds_scale))
        surf.blit(ds, (int(x - ds.get_width() / 2), int(bottom_y - ds.get_height() + foot_off)))
    else:
        d_spr = game.sprites.get_dora_frame(state, frame_idx, 1)
        if flash:
            d_spr = d_spr.copy()
            d_spr.fill((255, 255, 255, 160), special_flags=pygame.BLEND_RGB_ADD)
        ds = pygame.transform.scale(
            d_spr,
            (max(1, int(round(d_spr.get_width() * sx * scale_mult))), max(1, int(round(d_spr.get_height() * sy * scale_mult)))),
        )
        surf.blit(ds, (int(x - ds.get_width() / 2), int(bottom_y - ds.get_height())))


def draw_fox_character(
    game: Game,
    surf: pygame.Surface,
    x: float,
    bottom_y: float,
    state: str,
    frame_idx: int,
    sx: float,
    sy: float,
    mode: str,
    scale_mult: float = 1.0,
) -> None:
    """Draw the chasing fox scaled to the current graphics mode."""
    avg_s = (sx + sy) * 0.5 * scale_mult
    if mode == "modern":
        procedural.draw_modern_fox(surf, x, bottom_y, state, frame_idx, avg_s)
    elif mode == "classic16":
        f_spr = game.sprites.get_classic16_fox_frame(state, frame_idx)
        fs_scale = avg_s / 1.22
        fs = pygame.transform.scale(
            f_spr,
            (max(1, int(round(f_spr.get_width() * fs_scale))), max(1, int(round(f_spr.get_height() * fs_scale)))),
        )
        foot_off = int(round(3.0 * fs_scale))
        surf.blit(fs, (int(x - fs.get_width() / 2), int(bottom_y - fs.get_height() + foot_off)))
    else:
        f_spr = game.sprites.get_fox_frame(state, frame_idx, 1)
        fs = pygame.transform.scale(
            f_spr,
            (max(1, int(round(f_spr.get_width() * sx * scale_mult))), max(1, int(round(f_spr.get_height() * sy * scale_mult)))),
        )
        surf.blit(fs, (int(x - fs.get_width() / 2), int(bottom_y - fs.get_height())))


def _draw_skateboard(game: Game, surf: pygame.Surface, obj, sx: float, sy: float) -> None:
    """Draw detailed skateboard deck beneath the character's feet."""
    s_avg = (sx + sy) * 0.5
    bw = max(16, int(24 * s_avg))
    bh = max(3, int(3.8 * s_avg))
    bx = int(obj.x * sx - bw / 2)
    by = int(obj.draw_y * sy - bh)
    kick = max(2, int(2.4 * s_avg))
    if game.state == game.STATE_PLAYING:
        pygame.draw.line(surf, (168, 252, 224), (bx - int(8 * s_avg), by + bh // 2), (bx - int(2 * s_avg), by + bh // 2), max(1, int(0.9 * s_avg)))
        pygame.draw.line(surf, (255, 232, 128), (bx - int(6 * s_avg), by + bh), (bx - int(1 * s_avg), by + bh), max(1, int(0.7 * s_avg)))
    deck_pts = [
        (bx - kick // 2, by - kick // 2),
        (bx + kick, by),
        (bx + bw - kick, by),
        (bx + bw + kick // 2, by - kick // 2),
        (bx + bw, by + bh),
        (bx, by + bh),
    ]
    pygame.draw.polygon(surf, (20, 24, 34), deck_pts)
    pygame.draw.rect(surf, (64, 224, 168), (bx + 1, by + 1, max(2, bw - 2), max(1, bh - 1)), border_radius=max(1, bh // 2))
    pygame.draw.rect(surf, (252, 118, 148), (bx + 3, by + 1, max(2, bw - 6), max(1, bh // 2)), border_radius=1)
    pygame.draw.line(surf, (38, 44, 54), (bx + 2, by), (bx + bw - 2, by), max(1, int(0.8 * s_avg)))
    wr = max(2, int(2.3 * s_avg))
    for wx in (bx + wr + 2, bx + bw - wr - 2):
        pygame.draw.rect(surf, (176, 188, 202), (wx - max(1, wr // 2), by + bh - 1, max(2, wr), max(1, int(1.6 * s_avg))))
        pygame.draw.circle(surf, (24, 22, 32), (wx, by + bh + 1), wr + 1)
        pygame.draw.circle(surf, (255, 226, 78), (wx, by + bh + 1), wr)
        pygame.draw.circle(surf, (255, 252, 210), (wx - max(0, wr // 4), by + bh), max(1, wr // 2))


def draw_world_entities(game: Game, surf: pygame.Surface, sx: float, sy: float, mode: str, font_sm) -> None:
    """Depth-sort and draw obstacles, fox, player, collectibles, power-ups, auras, and particles."""
    items = [(settings.LANE_Y[o.lane], "obs", o) for o in game.spawner.obstacles]
    items.append((game.player.ground_y - 0.05, "fox", game.fox))
    items.append((game.player.ground_y + 0.1, "player", game.player))
    items.sort(key=lambda t: t[0])

    for _, kind, obj in items:
        if kind == "obs":
            rect = obj.get_hitbox()
            srect = pygame.Rect(int(rect.x * sx), int(rect.y * sy), max(2, int(rect.w * sx)), max(2, int(rect.h * sy)))
            if mode == "modern":
                obstacles_art.draw_modern_obstacle(
                    surf, obj.kind, srect, (sx + sy) * 0.5, anim_time=game.bg.anim_time
                )
            elif mode == "classic16":
                c_spr = game.sprites.get_classic16_obstacle_sprite(obj.kind, obj.width, obj.height)
                surf.blit(pygame.transform.scale(c_spr, srect.size), srect.topleft)
            else:
                spr = game.sprites.get_obstacle_sprite(obj.kind, 1)
                if spr is not None:
                    surf.blit(pygame.transform.scale(spr, srect.size), srect.topleft)
                else:
                    procedural.draw_missing_placeholder(surf, srect, obj.color)
        elif kind == "fox":
            fx = obj.get_screen_x(game.player.x)
            fy = game.player.ground_y - obj.get_hop_offset()
            pygame.draw.ellipse(surf, (24, 34, 24), (int((fx - 10) * sx), int((game.player.ground_y - 2) * sy), int(20 * sx), max(2, int(4 * sy))))
            draw_fox_character(game, surf, fx * sx, fy * sy, obj.state, obj.get_frame_index(), sx, sy, mode)
        else:
            sh = obj.get_shadow_rect()
            pygame.draw.ellipse(surf, (24, 34, 24), (int(sh.x * sx), int(sh.y * sy), max(4, int(sh.w * sx)), max(2, int(sh.h * sy))))
            flash = int(obj.hit_flash * 16) % 2 == 1
            board_lift = 3.2 * sy if game.powerups.has_skateboard else 0.0
            if game.powerups.has_skateboard:
                _draw_skateboard(game, surf, obj, sx, sy)
            draw_player_character(game, surf, obj.x * sx, obj.draw_y * sy - board_lift, obj.state, obj.get_frame_index(), sx, sy, mode, flash=flash)

    game.collectibles.draw(surf, sx, sy, mode, game.sprites)
    game.powerups.draw(surf, sx, sy, mode, game.sprites)
    if game.powerups.has_shield:
        rad = max(10, int(14 * (sx + sy) * 0.5))
        pygame.draw.circle(surf, (72, 224, 240), (int(game.player.x * sx), int((game.player.draw_y - 11) * sy)), rad, max(1, int(sx)))
    if game.boost_timer > 0.0:
        rad = max(12, int(16 * (sx + sy) * 0.5))
        pygame.draw.circle(surf, (255, 224, 72), (int(game.player.x * sx), int((game.player.draw_y - 12) * sy)), rad, max(1, int(1.5 * sx)))
    game.particles.draw(surf, sx, sy, mode, font_sm)


def render_frame(game: Game) -> None:
    """Render the complete frame for the active state and present it to the display."""
    surf = game.gfx.get_render_surface(game.screen.get_size())
    rw, rh = surf.get_size()
    sx, sy = game.gfx.get_scales((rw, rh))
    mode = game.gfx.mode
    acc = game.settings_mgr.saved["accessibility"]
    ui_scale = float(game.settings_mgr.saved["display"]["ui_scale"])
    scale_factor = (sx + sy) * 0.5
    theme = ui.get_theme(mode, high_contrast=bool(acc["high_contrast"]))
    font_sm = game.fonts.get(mode, max(8, int(9 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
    font_md = game.fonts.get(mode, max(12, int(13 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
    font_lg = game.fonts.get(mode, max(16, int(19 * scale_factor)), ui_scale=min(1.5, ui_scale), large_text=bool(acc["large_text"]))
    stage = get_stage(game.stage_index)
    bg_stage = menus.MENU_STAGE if game.state in (game.STATE_MENU, game.STATE_SKINS, game.STATE_HOW_TO) else stage

    boost_active = game.boost_timer > 0.0
    reduced_motion = bool(acc["reduced_motion"])
    game.bg.draw(
        surf, bg_stage, mode=mode, low_end=game.low_end,
        reduced_motion=reduced_motion, boost_active=boost_active,
    )

    if game.state in (game.STATE_PLAYING, game.STATE_STAGE_INTRO, game.STATE_PAUSED, game.STATE_GAME_OVER):
        draw_world_entities(game, surf, sx, sy, mode, font_sm)

    game.bg.draw_foreground(
        surf, bg_stage, mode=mode, low_end=game.low_end,
        reduced_motion=reduced_motion, boost_active=boost_active and game.state == game.STATE_PLAYING,
    )

    if game.state in (game.STATE_MENU, game.STATE_SKINS, game.STATE_HOW_TO):
        game.particles.draw(surf, sx, sy, mode)

    if game.catch_flash > 0.0:
        flash = pygame.Surface((rw, rh), pygame.SRCALPHA)
        flash.fill((255, 230, 210, int(190 * game.catch_flash)))
        surf.blit(flash, (0, 0))

    # Subtle dark atmospheric vignette for scary biomes & close fox tension
    if not game.low_end and game.state in (game.STATE_PLAYING, game.STATE_PAUSED, game.STATE_STAGE_INTRO):
        if stage.id in _DARK_BIOMES:
            surf.blit(_get_vignette((rw, rh), "dark", 3 if stage.id in ("midnight", "swamp") else 2), (0, 0))
        if game.fox.danger >= 55.0:
            lvl = 1 if game.fox.danger < 75.0 else (2 if game.fox.danger < 90.0 else 3)
            vig = _get_vignette((rw, rh), "danger", lvl)
            surf.blit(vig, (0, 0))

    game._btn_rects = []
    game._tab_rects = []
    game._row_rects = []
    game._footer_rects = []
    game._skin_btn_rects = []
    dist_m = int(game.distance_px / settings.PIXELS_PER_METER)

    if game.state in (game.STATE_PLAYING, game.STATE_STAGE_INTRO, game.STATE_PAUSED):
        gp = game.settings_mgr.saved["gameplay"]
        opts = {
            "show_fps": bool(gp["show_fps"]),
            "show_distance": bool(gp["show_distance"]),
            "show_fox_meter": bool(gp["show_fox_meter"]),
            "visual_sound_indicators": bool(acc["visual_sound_indicators"]),
        }
        game._boost_btn_rect = ui.draw_hud(
            surf, theme, font_sm, int(game.score), dist_m, game.coins_this_run,
            game.scroll_speed, stage.name, game.fox.danger, game.powerups, game.sprites,
            mode, opts, game.fps, game.audio.last_visual_indicator,
            boost_charge=game.boost_charge,
            boost_goal=settings.SPECIAL_BOOST_COINS,
            boost_active=game.boost_timer > 0.0,
            boost_ratio=game.boost_timer / max(0.01, settings.SPECIAL_BOOST_DURATION),
            boost_key_name=game.input_mgr.get_key_name("boost"),
            stage_index=game.stage_index,
            stage_total=len(STAGES),
            biome_slow_active=False,
        )

    if game.state == game.STATE_MENU:
        menus.draw_menu(game, surf, theme, font_sm, font_lg)
    elif game.state == game.STATE_SKINS:
        menus.draw_skins_menu(game, surf, theme, font_sm, font_md)
    elif game.state == game.STATE_STAGE_SELECT:
        menus.draw_stage_select(game, surf, theme, font_sm, font_md)
    elif game.state == game.STATE_HOW_TO:
        menus.draw_how_to(game, surf, theme, font_sm, font_md)
    elif game.state == game.STATE_SETTINGS:
        settings_menu.draw_settings(game, surf, theme, font_sm, font_md)
    elif game.state == game.STATE_STAGE_INTRO:
        menus.draw_stage_intro(game, surf, stage, font_md, sx, sy)
    elif game.state == game.STATE_PAUSED:
        menus.draw_pause(game, surf, theme, font_sm, font_md)
    elif game.state == game.STATE_GAME_OVER:
        menus.draw_game_over(game, surf, theme, font_sm, font_md, font_lg, dist_m)

    if game.state == game.STATE_PLAYING and game.stage_intro_timer > 0.0:
        menus.draw_stage_intro(game, surf, stage, font_md, sx, sy)

    game.fader.draw(surf)
    shake = (0, 0)
    if game.shake_timer > 0.0:
        amp = max(1, int(3 * scale_factor))
        shake = (random.randint(-amp, amp), random.randint(-amp, amp))
    brightness = float(game.settings_mgr.saved["display"]["brightness"]) / 100.0
    game.gfx.present(
        surf, game.screen, dt=getattr(game, "_last_dt", 1.0 / 60.0),
        shake_offset=shake, brightness=brightness, reduced_motion=reduced_motion,
    )
    pygame.display.flip()
