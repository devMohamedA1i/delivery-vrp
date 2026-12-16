"""CLI for geo-delivery-vrp."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import solve_vrp

DEMO_CUSTOMERS = {
    "c1": {"x": 1, "y": 0, "demand": 4},
    "c2": {"x": 2, "y": 0, "demand": 4},
    "c3": {"x": 10, "y": 0, "demand": 4},
    "c4": {"x": 11, "y": 0, "demand": 4},
}


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-delivery-vrp", description="Solve a capacitated VRP instance."
    )
    p.add_argument(
        "--input", type=Path, default=None, help="JSON {depot: [x,y], customers: {...}, capacity}"
    )
    p.add_argument("--capacity", type=float, default=10)
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--windows", action="store_true", help="enforce ready/due time windows")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.input:
            data = json.loads(args.input.read_text(encoding="utf-8"))
            depot = data.get("depot", [0, 0])
            customers = data.get("customers", {})
            capacity = data.get("capacity", args.capacity)
        else:
            depot, customers, capacity = [0, 0], DEMO_CUSTOMERS, args.capacity
        result = solve_vrp(
            depot, customers, capacity=capacity, speed=args.speed, use_windows=args.windows
        )
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"vehicles={result['vehicle_count']} distance={result['total_distance']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
