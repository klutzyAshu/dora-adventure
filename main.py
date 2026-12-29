"""Entry point for Dora's Adventure - The Endless Escape."""
from __future__ import annotations

import argparse
import os
import sys

import settings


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
    from game import Game

    settings.ensure_directories()
    pygame.init()
    try:
        screen = pygame.display.set_mode(
            (settings.DEFAULT_WINDOW_WIDTH, settings.DEFAULT_WINDOW_HEIGHT)
        )
        pygame.display.set_caption(settings.GAME_TITLE)
        clock = pygame.time.Clock()
        game = Game(screen, windowed=args.windowed or True, low_end=args.low_end)

        if args.smoke_test:
            game.start_new_run()
            dt = 1.0 / settings.TARGET_FPS
            for frame in range(600):
                # Exercise controls during smoke test
                if frame == 30:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("jump")))
                elif frame == 35:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("jump")))
                elif frame == 90:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("left")))
                elif frame == 95:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("left")))
                elif frame == 150:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("slide")))
                elif frame == 155:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("slide")))
                elif frame == 210:
                    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=game.input_mgr.get_key("right")))
                elif frame == 215:
                    game.handle_event(pygame.event.Event(pygame.KEYUP, key=game.input_mgr.get_key("right")))
                for event in pygame.event.get():
                    game.handle_event(event)
                game.update(dt)
                game.render()
                if game.state == Game.STATE_GAME_OVER:
                    game.start_new_run()
            print(f"SMOKE TEST PASSED: 600 frames, distance={game.distance_px/settings.PIXELS_PER_METER:.1f}m, score={int(game.score)}")
            return 0

        while game.running:
            dt = clock.tick(settings.TARGET_FPS) / 1000.0
            for event in pygame.event.get():
                game.handle_event(event)
            game.update(dt)
            game.render()
        return 0
    finally:
        pygame.quit()


if __name__ == "__main__":
    sys.exit(main())
