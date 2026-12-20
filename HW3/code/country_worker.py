"""Generate travel illustrations in the course worker image."""

import argparse
import csv
import json
import re
import signal
import time
from datetime import datetime, timezone
from pathlib import Path


FIELDS = ("id", "country_name", "audience_type", "visual_checklist", "wish", "greeting", "prompt")


def load_countries(path: Path) -> list[dict[str, str]]:
    """Load and validate country orders, preserving their IDs and order."""
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or any(field not in reader.fieldnames for field in FIELDS):
            raise ValueError(f"CSV must contain: {', '.join(FIELDS)}")
        orders = list(reader)
    if not orders:
        raise ValueError("The country orders CSV is empty.")
    ids = set()
    for row in orders:
        if any(not isinstance(row.get(field), str) or not row[field].strip() for field in FIELDS):
            raise ValueError("Every country order must have nonempty required fields.")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", row["id"]) or row["id"] in ids:
            raise ValueError(f"Invalid or duplicate order ID: {row['id']!r}")
        ids.add(row["id"])
    return orders


def run(path: Path, output: Path, steps: list[str], pause_after: int | None = None) -> None:
    """Write travel text and/or draw illustrations for a shard of country orders."""
    orders = load_countries(path)
    if not steps or len(set(steps)) != len(steps) or any(
        step not in {"text", "illustration"} for step in steps
    ):
        raise ValueError("Select the text and/or illustration steps once each.")
    if pause_after is not None and (
        "illustration" not in steps or not 0 < pause_after < len(orders)
    ):
        raise ValueError("The pause point must be between the first and last illustration.")

    started_at = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter()
    metrics: dict[str, dict] = {}
    if "text" in steps:
        stats: dict = {"load_s": None, "latency_s": {}}
        metrics["text"] = stats
        for order in orders:
            start = time.perf_counter()
            folder = output / "cards" / order["id"]
            folder.mkdir(parents=True, exist_ok=True)
            card = {**order, "image_prompt": order["prompt"]}
            (folder / "card.json").write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
            stats["latency_s"][order["id"]] = round(time.perf_counter() - start, 3)

    if "illustration" in steps:
        # These functions and the GPU dependencies are provided by the course image.
        from batch_inference import draw_illustration, load_image_model

        stats = {"load_s": None, "latency_s": {}}
        metrics["illustration"] = stats
        start = time.perf_counter()
        model = load_image_model()
        stats["load_s"] = round(time.perf_counter() - start, 3)
        for number, order in enumerate(orders, 1):
            start = time.perf_counter()
            folder = output / "cards" / order["id"]
            card = json.loads((folder / "card.json").read_text(encoding="utf-8"))
            picture = draw_illustration(model, card["image_prompt"])
            picture.save(folder / "illustration.png")
            stats["latency_s"][order["id"]] = round(time.perf_counter() - start, 3)
            print(f"Saved {number}/{len(orders)}: {order['country_name']} ({order['id']})", flush=True)
            if number == pause_after:
                print("Paused for the interruption exercise; cancel this Job.", flush=True)
                signal.pause()

    report = {
        "n": len(orders),
        "countries_csv": str(path),
        "started_at": started_at,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "runtime_s": round(time.perf_counter() - started, 3),
        "steps": metrics,
    }
    (output / "metrics_batch.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--countries", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--step", choices=("text", "illustration"), action="append", required=True)
    parser.add_argument("--pause-after", type=int)
    args = parser.parse_args()
    run(args.countries, args.out, args.step, args.pause_after)


if __name__ == "__main__":
    main()
