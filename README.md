# geo-delivery-vrp

Capacitated Vehicle Routing Problem (VRP) heuristic (Clark–Wright savings) with optional time-window constraints. A Python package for geospatial geometry, spatial indexing, and routing that runs locally, with a test suite designed to pass completely offline.

## Problem

Delivery routing balances vehicle capacity against distance. This solver merges savings-positive customers into routes, respecting capacity and optional ready/due windows with waiting.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Solve the demo instance:

```bash
geo-delivery-vrp --capacity 10 --json
```

3. Custom instance file:

```bash
geo-delivery-vrp --input instance.json --windows --json
```

## Architecture

Savings `d(depot,a)+d(depot,b)-d(a,b)` rank merges; end-point routes combine when capacity and (optionally) windows allow. Route timing simulates travel at speed with waiting until ready times and service durations.

## Usage

```python
from geo_delivery_vrp import solve_vrp

result = solve_vrp((0, 0), customers, capacity=10)
print(result["total_distance"])
```

CLI flags: `--input PATH`, `--capacity`, `--speed`, `--windows`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
