"""Entry point for Dora's Adventure - The Endless Escape."""
from __future__ import annotations

import argparse
import os
import sys

from dora import settings


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=settings.GAME_TITLE)
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run headless for 600 frames using SDL_VIDEODRIVER=dummy and exit.",
    )
    parser.add_argument(
        "--windowed",
        action="store_true",
        help="Force windowed display mode on startup.",
    )
    parser.add_argument(
        "--low-end",
        action="store_true",
        help="Enable low-end performance profile (reduced particles/parallax).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.smoke_test:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    import pygame
    from dora.game import Game

    settings.ensure_directories()
    pygame.init()
    try:
        disp_flags = 0 if args.smoke_test else pygame.RESIZABLE
        screen = pygame.display.set_mode(
            (settings.DEFAULT_WINDOW_WIDTH, settings.DEFAULT_WINDOW_HEIGHT),
            disp_flags,
        )
        pygame.display.set_caption(settings.GAME_TITLE)
        clock = pygame.time.Clock()
        game = Game(screen, windowed=args.windowed or True, low_end=args.low_end)

        if args.smoke_test:
            game.start_new_run()
            dt = 1.0 / settings.TARGET_FPS
            for frame in range(600):
                # Exercise controls during smoke test (after stage intro finishes)
                if frame == 180:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("jump")))
                elif frame == 185:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("jump")))
                elif frame == 240:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("left")))
                elif frame == 245:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("left")))
                elif frame == 300:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("slide")))
                elif frame == 305:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("slide")))
                elif frame == 360:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("right")))
                elif frame == 365:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("right")))
                elif frame == 420:
                    # Exercise stage progression across stages without crashing
                    game.force_distance(420.0)
                for event in pygame.event.get():
                    game.handle_event(event)
                game.update(dt)
                game.render()
                if game.state == Game.STATE_GAME_OVER:
                    game.start_new_run()
            print(f"SMOKE TEST PASSED: 600 frames, distance={game.distance_px/settings.PIXELS_PER_METER:.1f}m, score={int(game.score)}")
            return 0

        while game.running:
            fps_cap = game.display_mgr.fps_limit
            dt = clock.tick(fps_cap if fps_cap > 0 else 0) / 1000.0
            for event in pygame.event.get():
                game.handle_event(event)
            game.update(dt)
            game.render()
        return 0
    finally:
        pygame.quit()


if __name__ == "__main__":
    sys.exit(main())
