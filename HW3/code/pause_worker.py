"""Run the country worker with a pause for the cancellation demo."""

import sys
from pathlib import Path

from country_worker import load_countries, run as run_countries


def run(csv_path: Path, output: Path, pause_after: int, order_count: int) -> None:
    """Draw the assigned orders and pause at the cancellation checkpoint."""
    if len(load_countries(csv_path)) != order_count:
        raise ValueError("Order count does not match the CSV.")
    run_countries(csv_path, output, ["text", "illustration"], pause_after)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
