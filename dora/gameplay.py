"""Core gameplay loop: biome progression, slowdown easing, boost, and simulation."""
from __future__ import annotations

import random
from typing import TYPE_CHECKING

from dora import settings
from dora.player import Player
from dora.stages import STAGES, get_stage

if TYPE_CHECKING:
    from dora.game import Game


def draw_next_random_biome(game: Game, exclude: int | None = None) -> int:
    """Draw next biome index from a shuffled bag so every biome appears before repeating."""
    if not game._biome_bag:
        game._biome_bag = list(range(len(STAGES)))
        random.shuffle(game._biome_bag)
    if exclude is not None and len(game._biome_bag) > 1 and game._biome_bag[-1] == exclude:
        for i in range(len(game._biome_bag) - 1):
            if game._biome_bag[i] != exclude:
                game._biome_bag[-1], game._biome_bag[i] = game._biome_bag[i], game._biome_bag[-1]
                break
    return game._biome_bag.pop()


def biome_slowdown_mult(game: Game) -> float:
    """Biomes blend seamlessly at full speed without slowing down gameplay."""
    return 1.0


def check_stage_progression(game: Game) -> None:
    """Seamlessly blend to a new random biome without pausing or slowing gameplay."""
    dist_m = game.distance_px / settings.PIXELS_PER_METER
    if dist_m < game.next_biome_m:
        return
    prev_stage = get_stage(game.stage_index)
    new_idx = game.stage_index
    while dist_m >= game.next_biome_m:
        new_idx = draw_next_random_biome(game, exclude=new_idx)
        game.biomes_visited += 1
        game.next_biome_m += settings.BIOME_SEGMENT_M
    game.stage_index = new_idx
    game.loop_count = game.biomes_visited // len(STAGES)
    game.stage_diff_mult = 1.0 + min(0.45, game.biomes_visited * 0.03) + 0.10 * game.loop_count
    game.biome_slowdown_timer = 0.0
    game.bg.trigger_crossfade(prev_stage)
    game.save_sys.unlock_stage(new_idx)
    game.audio.play_music(get_stage(new_idx).music_id)
    game._begin_stage_intro()


def activate_special_boost(game: Game) -> bool:
    """Spend 20 boost-charge points (coins stay untouched!) to launch Turbo Boost."""
    if game.boost_timer > 0.0 or game.boost_charge < settings.SPECIAL_BOOST_COINS:
        return False
    game.boost_charge = 0
    game.boost_timer = settings.SPECIAL_BOOST_DURATION
    game.fox.apply_repellent(settings.SPECIAL_BOOST_PUSHBACK, settings.SPECIAL_BOOST_DURATION)
    game.shake_timer = 0.16
    game.audio.play_sfx("powerup_whoosh", "sfx")
    game.audio.play_sfx("stage_transition", "sfx")
    if game.gfx.particles_enabled:
        game.particles.emit_sparkles(game.player.x, game.player.draw_y - 12, color=(72, 240, 255), count=14)
    game.particles.emit_text("TURBO BOOST!", game.player.x, game.player.draw_y - 28, color=(255, 232, 72))
    return True


def update_game(game: Game, dt: float) -> None:
    """Advance game simulation, audio, transitions, and active gameplay by dt seconds."""
    dt = max(0.0, min(dt, 0.05))
    game._last_dt = dt
    if dt > 0:
        game.fps = game.fps * 0.9 + (1.0 / dt) * 0.1
    game.fader.update(dt)
    game.audio.update(dt)
    if game.status_banner_timer > 0.0:
        game.status_banner_timer = max(0.0, game.status_banner_timer - dt)
    if game.shake_timer > 0.0:
        game.shake_timer = max(0.0, game.shake_timer - dt)

    stage = get_stage(game.stage_index)
    reduced = game.settings_mgr.get("accessibility", "reduced_motion")

    if game.state in (
        game.STATE_MENU,
        game.STATE_SKINS,
        game.STATE_STAGE_SELECT,
        game.STATE_HOW_TO,
        game.STATE_SETTINGS,
    ):
        game.menu_anim_time += dt
        hover_rate = 10.0 * dt
        for i in range(len(game.menu_hover_t)):
            target = 1.0 if i == game.menu_idx else 0.0
            if reduced:
                game.menu_hover_t[i] = target
            else:
                game.menu_hover_t[i] += (target - game.menu_hover_t[i]) * min(1.0, hover_rate)
        bg_speed = 24.0 if not reduced else 0.0
        game.bg.update(dt, bg_speed)
        p_type = "petal" if game.state in (game.STATE_MENU, game.STATE_SKINS, game.STATE_HOW_TO) else stage.particle_type
        game.particles.update(dt, p_type, bg_speed, game.gfx.particles_enabled, game.low_end, reduced)
        game.input_mgr.begin_frame()
        return

    if game.state == game.STATE_GAME_OVER:
        game.game_over_timer = min(1.0, game.game_over_timer + dt)
        game.input_mgr.begin_frame()
        return

    if game.state == game.STATE_STAGE_INTRO:
        game.stage_intro_timer -= dt
        game.bg.update(dt, game.scroll_speed * 0.55)
        game.particles.update(
            dt, stage.particle_type, game.scroll_speed * 0.55, game.gfx.particles_enabled, game.low_end, reduced
        )
        game.player.anim_time += dt
        game.fox.anim_time += dt
        if game.stage_intro_timer <= 0.0:
            game.state = game.STATE_PLAYING
        game.input_mgr.begin_frame()
        return

    if game.state != game.STATE_PLAYING:
        game.input_mgr.begin_frame()
        return

    diff = settings.DIFFICULTIES[game.settings_mgr.get("gameplay", "difficulty")]
    speed_mult = settings.GAME_SPEEDS[game.settings_mgr.get("gameplay", "game_speed")]

    if game.fox.catching:
        game.catch_flash = max(0.0, game.catch_flash - dt * 1.4)
        game.fox.update(
            dt, game.elapsed, game.scroll_speed,
            diff["fox_speed_mult"] * game.stage_diff_mult,
            diff["fox_catchup_mult"], speed_mult,
            distance_m=game.distance_px / settings.PIXELS_PER_METER,
        )
        if game.fox.catch_complete:
            dist_m = game.distance_px / settings.PIXELS_PER_METER
            game.new_record = game.save_sys.record_run(int(game.score), dist_m, game.coins_this_run)
            game.high_score = game.save_sys.high_score
            game.audio.play_sfx("new_record" if game.new_record else "game_over", "sfx")
            game.game_over_timer = 0.0
            game.gameover_idx = 0
            game.state = game.STATE_GAME_OVER
        game.input_mgr.begin_frame()
        return

    game.elapsed += dt
    if game.stage_intro_timer > 0.0:
        game.stage_intro_timer = max(0.0, game.stage_intro_timer - dt)
    if game.boost_timer > 0.0:
        game.boost_timer = max(0.0, game.boost_timer - dt)
        if game.gfx.particles_enabled:
            game.particles.emit_boost_trail(game.player.x, game.player.draw_y)
    game.biome_slowdown_timer = 0.0

    boost_mult = settings.SPECIAL_BOOST_SPEED_MULT if game.boost_timer > 0.0 else 1.0
    # Gentle capped biome speed growth so long runs stay thrilling, never frantic
    stage_bonus = 1.0 + min(10, game.biomes_visited) * settings.STAGE_SPEED_BONUS
    slow_mult = biome_slowdown_mult(game)
    base_speed = (
        min(settings.MAX_SCROLL_SPEED, diff["start_speed"] + game.elapsed * settings.SPEED_RAMP_PER_SEC)
        * stage_bonus
        * game.powerups.speed_multiplier
        * boost_mult
        * slow_mult
    )
    game.scroll_speed = base_speed * speed_mult
    dx = game.scroll_speed * dt
    game.distance_px += dx
    game.score += dx * 0.1
    check_stage_progression(game)

    stage = get_stage(game.stage_index)
    game.bg.update(dt, game.scroll_speed)
    game.particles.update(dt, stage.particle_type, game.scroll_speed, game.gfx.particles_enabled, game.low_end, reduced)

    game.player.update(dt, game.input_mgr)
    if game.player.just_jumped:
        game.audio.play_sfx("jump", "sfx")
    elif game.player.just_slid:
        game.audio.play_sfx("slide", "sfx")
    elif game.player.just_landed:
        game.audio.play_sfx("land", "sfx")
        if game.gfx.particles_enabled:
            game.particles.emit_dust(game.player.x, game.player.ground_y)
    if game.player.just_switched_lane:
        game.audio.play_sfx("lane_switch", "sfx")

    # Subtle rhythmic footsteps on run contact frames
    if game.player.state == Player.STATE_RUN and game.player.is_grounded:
        f_idx = game.player.get_frame_index()
        if f_idx != game._last_step_frame:
            game._last_step_frame = f_idx
            if f_idx in (0, 3):
                game.audio.play_sfx("footstep", "sfx")
    else:
        game._last_step_frame = -1

    # Gentle stage ambient audio cues
    game._ambient_timer -= dt
    if game._ambient_timer <= 0.0:
        game.audio.play_ambient(stage.id)
        game._ambient_timer = random.uniform(4.5, 8.5)

    game.spawner.update(dt, game.scroll_speed, diff["gap_multiplier"], stage)
    player_box = game.player.get_hitbox()

    _update_collectibles_and_powerups(game, dt, player_box)

    game.fox.update(
        dt, game.elapsed, game.scroll_speed,
        diff["fox_speed_mult"] * game.stage_diff_mult * slow_mult,
        diff["fox_catchup_mult"], speed_mult,
        distance_m=game.distance_px / settings.PIXELS_PER_METER,
    )
    if game.fox.just_snarled:
        game.audio.play_sfx("fox_growl", "fox")
    if game.fox.just_lunged:
        game.audio.play_sfx("fox_lunge", "fox")

    _check_obstacle_collisions(game, player_box)
    game.input_mgr.begin_frame()


def _update_collectibles_and_powerups(game: Game, dt: float, player_box) -> None:
    """Process coin pickups, boost charging, and power-up activations."""
    for coin, val in game.collectibles.update(
        dt, game.scroll_speed, game.player.x, game.player.draw_y, player_box,
        game.powerups.has_magnet, game.powerups.has_double_coins,
        game.spawner.last_window_safe_lane, game.spawner.obstacles,
    ):
        game.coins_this_run += val
        game.score += val * 10
        if game.boost_timer <= 0.0:
            prev_charge = game.boost_charge
            game.boost_charge = min(settings.SPECIAL_BOOST_COINS, game.boost_charge + val)
            if prev_charge < settings.SPECIAL_BOOST_COINS <= game.boost_charge:
                game.audio.play_sfx("new_record", "sfx")
                game.particles.emit_text(
                    f"BOOST READY [{game.input_mgr.get_key_name('boost')}]!",
                    game.player.x, game.player.draw_y - 30, (72, 240, 255),
                )
        game.fox.on_coin_collected()
        game.audio.play_sfx("coin", "sfx")
        if game.gfx.particles_enabled:
            game.particles.emit_sparkles(coin.x, coin.y)
        game.particles.emit_text(f"+{val}", coin.x, coin.y - 6)

    for kind, snd_id in game.powerups.update(dt, game.scroll_speed, player_box, game.spawner.last_window_safe_lane):
        col = settings.POWERUP_DEFS[kind]["color"]
        game.audio.play_sfx(snd_id, "sfx")
        if game.gfx.particles_enabled:
            game.particles.emit_sparkles(game.player.x, game.player.draw_y - 12, color=col, count=12)
        game.particles.emit_text(game.powerups.banner_message, game.player.x, game.player.draw_y - 26, color=col)
        if kind == "fox_repellent":
            game.fox.apply_repellent(150.0, 5.0)


def _check_obstacle_collisions(game: Game, player_box) -> None:
    """Resolve obstacle collisions, Turbo Boost smashing, shield/skateboard saves, and hits."""
    for obs in game.spawner.obstacles:
        if obs.hit:
            continue
        # Match collision strictly to visual Y position so lane dodging feels fair and exact
        if abs(game.player.y_base - settings.LANE_Y[obs.lane]) < 12.0:
            if player_box.colliderect(obs.get_hitbox()):
                if game.boost_timer > 0.0:
                    obs.hit = True
                    game.score += 25
                    game.audio.play_sfx("hit", "sfx")
                    if game.gfx.particles_enabled:
                        game.particles.emit_sparkles(
                            obs.x + obs.width * 0.5, settings.LANE_Y[obs.lane] - 8, (72, 240, 255), count=10
                        )
                    game.particles.emit_text(
                        "+25", obs.x + obs.width * 0.5, settings.LANE_Y[obs.lane] - 18, (72, 240, 255)
                    )
                    continue
                if not game.player.is_invulnerable:
                    obs.hit = True
                    saved_by = game.powerups.consume_protection()
                    if saved_by is not None:
                        game.audio.play_sfx("shield_break", "sfx")
                        game.player.invuln_timer = 0.75
                        msg = "Board Saved You!" if saved_by == "skateboard" else "Shield Broken!"
                        col = settings.POWERUP_DEFS[saved_by]["color"]
                        game.particles.emit_text(msg, game.player.x, game.player.draw_y - 24, col)
                    else:
                        game.audio.play_sfx("hit", "sfx")
                        game.player.trigger_hit()
                        game.shake_timer = 0.22
                        if game.gfx.particles_enabled:
                            if obs.kind == "water_pit":
                                game.particles.emit_mud_splash(game.player.x, game.player.ground_y)
                            else:
                                game.particles.emit_dust(game.player.x, game.player.ground_y)
                        game.fox.on_player_hit(shielded=False)
                        if game.fox.catching:
                            game.audio.play_sfx("fox_lunge", "fox")
                            game.catch_flash = 1.0
                            break
