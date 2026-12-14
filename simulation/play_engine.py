from dataclasses import dataclass
from random import Random


@dataclass
class PlayResult:
    """Result of an individual synthetic football play."""

    play_type: str
    yards: int = 0
    completed: bool = False
    intercepted: bool = False
    sacked: bool = False
    fumble_lost: bool = False
    seconds_elapsed: int = 0

    @property
    def turnover(self) -> bool:
        return self.intercepted or self.fumble_lost


class PlayEngine:
    """Generate reproducible synthetic football plays."""

    def __init__(self, seed: int = 42):
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an integer.")
        if seed < 0:
            raise ValueError("seed cannot be negative.")
        self.rng = Random(seed)

    def simulate_pass(self) -> PlayResult:
        """Generate a synthetic passing play."""

        outcome = self.rng.random()

        if outcome < 0.07:
            return PlayResult(
                play_type="PASS",
                yards=-self.rng.randint(3, 10),
                sacked=True,
                seconds_elapsed=30
            )

        if outcome < 0.10:
            return PlayResult(
                play_type="PASS",
                intercepted=True,
                seconds_elapsed=6
            )

        if outcome < 0.70:
            return PlayResult(
                play_type="PASS",
                yards=self.rng.randint(1, 25),
                completed=True,
                seconds_elapsed=25
            )

        return PlayResult(
            play_type="PASS",
            seconds_elapsed=6
        )

    def simulate_run(self) -> PlayResult:
        """Generate a synthetic rushing play."""

        return PlayResult(
            play_type="RUN",
            yards=self.rng.randint(-3, 12),
            fumble_lost=self.rng.random() < 0.01,
            seconds_elapsed=30
        )

    def simulate_play(self) -> PlayResult:
        """Select and simulate a play."""

        if self.rng.random() < 0.60:
            return self.simulate_pass()

        return self.simulate_run()
    