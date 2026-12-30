"""Fairness verification test: 10,000 spawn windows across all stages and difficulties."""
import random

from dora import settings
from dora.obstacles import ObstacleSpawner, window_has_safe_path
from dora.stages import STAGES


def test_spawner_fairness_10000_windows() -> None:
    rng = random.Random(42)
    spawner = ObstacleSpawner(rng=rng)
    difficulties = list(settings.DIFFICULTIES.values())

    checked = 0
    for i in range(10_000):
        stage = STAGES[i % len(STAGES)]
        diff = difficulties[(i // len(STAGES)) % len(difficulties)]
        speed = rng.uniform(diff["start_speed"], settings.MAX_SCROLL_SPEED)
        min_same = settings.MIN_SAME_LANE_GAP * diff["gap_multiplier"]
        min_land = settings.MIN_LANDING_GAP

        window = spawner.generate_window(
            spawn_x=float(settings.INTERNAL_WIDTH + 28),
            scroll_speed=speed,
            gap_multiplier=diff["gap_multiplier"],
            stage=stage,
        )
        assert window_has_safe_path(window, min_same_lane_gap=min_same, min_landing_gap=min_land), (
            f"Unfair window #{i} on stage={stage.id} diff={diff['label']}: {window}"
        )

        # Ensure water pits and poison plants always leave at least one lane completely open
        hazard_lanes = {o.lane for o in window if o.kind in ("water_pit", "poison_plant")}
        if hazard_lanes:
            occupied = {o.lane for o in window}
            assert len(occupied) < settings.NUM_LANES, (
                f"Lane hazard blocked all lanes on stage={stage.id}: {window}"
            )
        checked += 1

    assert checked == 10_000
