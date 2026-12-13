import argparse
from pathlib import Path

from simulation.engine import SimulationEngine
from simulation.box_score import (
    format_box_score,
    box_score_to_json,
)


def main() -> None:
    """Run a synthetic football simulation."""

    parser = argparse.ArgumentParser(
        description="Synthetic Football Simulation Lab"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42
    )

    parser.add_argument(
        "--export",
        action="store_true"
    )

    args = parser.parse_args()

    engine = SimulationEngine(seed=args.seed)

    game = engine.simulate_game()

    print(format_box_score(game))

    if args.export:

        output_dir = Path("reports/simulations")
        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        text_path = output_dir / "synthetic_game.txt"
        json_path = output_dir / "synthetic_game.json"

        text_path.write_text(
            format_box_score(game),
            encoding="utf-8"
        )

        json_path.write_text(
            box_score_to_json(game),
            encoding="utf-8"
        )

        print(f"\nText saved to: {text_path}")
        print(f"JSON saved to: {json_path}")


if __name__ == "__main__":
    main()