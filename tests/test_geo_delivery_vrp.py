import json

from geo_delivery_vrp import solve_vrp
from geo_delivery_vrp.cli import main

CUSTOMERS = {
    "c1": {"x": 1, "y": 0, "demand": 4},
    "c2": {"x": 2, "y": 0, "demand": 4},
    "c3": {"x": 10, "y": 0, "demand": 4},
    "c4": {"x": 11, "y": 0, "demand": 4},
}


def test_capacity_respected_and_grouping():
    result = solve_vrp((0, 0), CUSTOMERS, capacity=10)
    assert result["served"] == 4
    assert all(r["load"] <= 10 for r in result["routes"])
    # nearby customers share a vehicle; far_apart split
    groups = {frozenset(r["customers"]) for r in result["routes"]}
    assert frozenset({"c1", "c2"}) in groups


def test_time_windows():
    customers = {
        "early": {"x": 1, "y": 0, "demand": 1, "ready": 100, "due": 110},
        "late": {"x": 2, "y": 0, "demand": 1, "ready": 0, "due": 5},
    }
    result = solve_vrp((0, 0), customers, capacity=10, speed=1.0, use_windows=True)
    assert all(r["feasible"] for r in result["routes"])
    assert result["served"] == 2


def test_cli(capsys):
    assert main(["--capacity", "10", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["served"] == 4
