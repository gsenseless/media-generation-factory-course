#!/usr/bin/env python3
"""Generate illustrated city postcards with a Nebius Sana Endpoint."""

from __future__ import annotations

import argparse
import base64
import binascii
import csv
import json
import math
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid4

import requests
from dotenv import load_dotenv

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CITIES = REPOSITORY_ROOT / "HW1" / "cities.example.txt"
DEFAULT_RUNS_DIR = REPOSITORY_ROOT / "HW1" / "runs"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
REQUEST_TIMEOUT_SECONDS = 600


class PostcardError(Exception):
    """An expected configuration, input, or endpoint error."""


def read_cities(path: Path) -> list[str]:
    try:
        contents = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise PostcardError(f"Could not read UTF-8 city file {path}: {error}") from error

    cities = [line.strip() for line in contents.splitlines() if line.strip()]
    if not cities:
        raise PostcardError(f"City file contains no nonblank names: {path}")
    return cities


def endpoint_root(base_url: str) -> str:
    raw_url = base_url.strip()
    parsed = urlsplit(raw_url)
    try:
        parsed.port
    except ValueError as error:
        raise PostcardError("BASE_URL must have a valid host and port.") from error
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise PostcardError("BASE_URL must be an absolute HTTPS URL.")
    if parsed.query or parsed.fragment:
        raise PostcardError("BASE_URL must not contain a query string or fragment.")

    path = parsed.path.rstrip("/")
    if path.endswith("/v1"):
        path = path[:-3].rstrip("/")
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", "")).rstrip("/")


def load_config() -> tuple[str, str]:
    load_dotenv(REPOSITORY_ROOT / ".env")
    raw_base_url = os.environ.get("BASE_URL", "").strip()
    if raw_base_url == "https://your-endpoint-url":
        raise PostcardError("Set BASE_URL to your Nebius Endpoint URL in .env.")
    base_url = endpoint_root(raw_base_url)
    token = os.environ.get("TOKEN", "").strip()
    if not token or token == "replace-with-your-endpoint-token":
        raise PostcardError("Set TOKEN to the bearer token for your Nebius Endpoint in .env.")
    return base_url, token


def city_slug(city: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", city.lower()).strip("-")
    return slug or "city"


def postcard_prompt(city: str) -> str:
    return (
        f"Create a beautiful, richly detailed illustrated travel postcard artwork "
        f"depicting {city}. Use a charming hand-painted editorial illustration style, "
        "with distinctive local architecture, scenery, and warm atmospheric colors. "
        "The image must contain no text, letters, typography, captions, labels, "
        "watermarks, or lettering of any kind."
    )


def request_postcard(base_url: str, token: str, city: str) -> bytes:
    try:
        response = requests.post(
            f"{base_url}/v1/images/generations",
            headers={"Authorization": f"Bearer {token}"},
            json={"prompt": postcard_prompt(city), "size": "1024x1024"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException as error:
        raise PostcardError(f"Request for {city!r} failed: {error}") from error

    if not response.ok:
        raise PostcardError(
            f"Endpoint returned HTTP {response.status_code} while generating {city!r}."
        )

    try:
        payload = response.json()
        encoded_image = payload["data"][0]["b64_json"]
        image = base64.b64decode(encoded_image, validate=True)
    except (ValueError, KeyError, IndexError, TypeError, binascii.Error) as error:
        raise PostcardError(
            f"Endpoint returned an invalid image response for {city!r}."
        ) from error

    if not image.startswith(PNG_SIGNATURE):
        raise PostcardError(f"Endpoint response for {city!r} is not a PNG image.")
    return image


def write_measurements(run_dir: Path, rows: list[dict[str, object]]) -> None:
    with (run_dir / "measurements.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=(
                "index",
                "city",
                "filename",
                "elapsed_seconds",
                "image_bytes",
                "status",
            ),
        )
        writer.writeheader()
        writer.writerows(rows)


def write_manifest(
    run_dir: Path,
    *,
    started_at: str,
    cities: list[str],
    rows: list[dict[str, object]],
    status: str,
    hourly_rate_usd: float | None,
) -> None:
    request_seconds = sum(
        float(row["elapsed_seconds"])
        for row in rows
    )
    manifest: dict[str, object] = {
        "started_at": started_at,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "images_requested": len(cities),
        "images_saved": sum(row["status"] == "success" for row in rows),
        "request_seconds": round(request_seconds, 3),
        "hourly_rate_usd": hourly_rate_usd,
        "estimated_generation_cost_usd": (
            round(request_seconds / 3600 * hourly_rate_usd, 6)
            if hourly_rate_usd is not None
            else None
        ),
        "cost_estimate_excludes": ["startup", "idle time"],
    }
    if status != "running":
        manifest["completed_at"] = manifest["updated_at"]
    (run_dir / "run.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )


def generate(args: argparse.Namespace) -> int:
    # Validate all user-controlled inputs before creating the first paid request.
    cities = read_cities(args.cities)
    if args.hourly_rate_usd is not None and (
        not math.isfinite(args.hourly_rate_usd) or args.hourly_rate_usd <= 0
    ):
        raise PostcardError("--hourly-rate-usd must be a finite value greater than zero.")
    base_url, token = load_config()

    try:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        run_dir = args.output_dir / (
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
        )
        run_dir.mkdir()
    except OSError as error:
        raise PostcardError(f"Could not create run directory: {error}") from error

    started_at = datetime.now(timezone.utc).isoformat()
    rows: list[dict[str, object]] = []
    write_measurements(run_dir, rows)
    write_manifest(
        run_dir,
        started_at=started_at,
        cities=cities,
        rows=rows,
        status="running",
        hourly_rate_usd=args.hourly_rate_usd,
    )

    for index, city in enumerate(cities, start=1):
        filename = f"{index:03d}-{city_slug(city)}.png"
        started = time.monotonic()
        try:
            image = request_postcard(base_url, token, city)
            (run_dir / filename).write_bytes(image)
        except (PostcardError, OSError) as error:
            elapsed = round(time.monotonic() - started, 3)
            rows.append(
                {
                    "index": index,
                    "city": city,
                    "filename": "",
                    "elapsed_seconds": elapsed,
                    "image_bytes": 0,
                    "status": "failed",
                }
            )
            write_measurements(run_dir, rows)
            write_manifest(
                run_dir,
                started_at=started_at,
                cities=cities,
                rows=rows,
                status="failed",
                hourly_rate_usd=args.hourly_rate_usd,
            )
            raise PostcardError(
                f"Stopped at city {index}/{len(cities)} ({city!r}); "
                f"partial results are in {run_dir}: {error}"
            ) from error

        elapsed = round(time.monotonic() - started, 3)
        rows.append(
            {
                "index": index,
                "city": city,
                "filename": filename,
                "elapsed_seconds": elapsed,
                "image_bytes": len(image),
                "status": "success",
            }
        )
        write_measurements(run_dir, rows)
        write_manifest(
            run_dir,
            started_at=started_at,
            cities=cities,
            rows=rows,
            status="running",
            hourly_rate_usd=args.hourly_rate_usd,
        )
        print(f"[{index}/{len(cities)}] Saved {run_dir / filename} ({elapsed:.1f}s)")

    write_manifest(
        run_dir,
        started_at=started_at,
        cities=cities,
        rows=rows,
        status="completed",
        hourly_rate_usd=args.hourly_rate_usd,
    )
    print(f"Completed {len(cities)} postcards. Run data: {run_dir}")
    return 0


def estimate(args: argparse.Namespace) -> int:
    if args.n_cities <= 0:
        raise PostcardError("--n-cities must be a positive integer.")
    if not math.isfinite(args.seconds_per_image) or args.seconds_per_image <= 0:
        raise PostcardError("--seconds-per-image must be a finite value greater than zero.")
    if not math.isfinite(args.hourly_rate_usd) or args.hourly_rate_usd <= 0:
        raise PostcardError("--hourly-rate-usd must be a finite value greater than zero.")
    if not math.isfinite(args.startup_minutes) or args.startup_minutes < 0:
        raise PostcardError("--startup-minutes must be a finite nonnegative value.")

    generation_seconds = args.n_cities * args.seconds_per_image
    estimated_seconds = generation_seconds + args.startup_minutes * 60
    estimated_cost = estimated_seconds / 3600 * args.hourly_rate_usd
    print(f"Images: {args.n_cities}")
    print(f"Estimated image-generation time: {generation_seconds:.1f} seconds")
    print(f"Startup allowance: {args.startup_minutes:.1f} minutes")
    print(f"Estimated cost: ${estimated_cost:.4f} USD")
    print("Excludes idle time; actual billing and preemptible pricing may differ.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    generate_parser = subparsers.add_parser("generate", help="generate one PNG per city")
    generate_parser.add_argument("--cities", type=Path, default=DEFAULT_CITIES)
    generate_parser.add_argument("--output-dir", type=Path, default=DEFAULT_RUNS_DIR)
    generate_parser.add_argument(
        "--hourly-rate-usd",
        type=float,
        help="optional current endpoint hourly rate for a generation-only cost estimate",
    )
    generate_parser.set_defaults(handler=generate)

    estimate_parser = subparsers.add_parser("estimate", help="estimate generation GPU cost")
    estimate_parser.add_argument("--n-cities", type=int, default=1000)
    estimate_parser.add_argument("--seconds-per-image", type=float, required=True)
    estimate_parser.add_argument("--hourly-rate-usd", type=float, required=True)
    estimate_parser.add_argument("--startup-minutes", type=float, default=0)
    estimate_parser.set_defaults(handler=estimate)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return args.handler(args)
    except PostcardError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
