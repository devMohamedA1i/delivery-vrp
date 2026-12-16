"""Capacitated Vehicle Routing Problem heuristic (savings + time windows)."""

from __future__ import annotations

import math


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _route_time_ok(route, depot, customers, speed, start_time=0.0):
    """Check ready/due windows with waiting; returns (ok, finish, distance)."""
    current = depot
    clock = float(start_time)
    total = 0.0
    for cid in route:
        customer = customers[cid]
        leg = dist(current, (customer["x"], customer["y"]))
        total += leg
        clock += leg / speed
        ready = float(customer.get("ready", 0) or 0)
        due = customer.get("due")
        if clock < ready:
            clock = ready
        if due is not None and clock > float(due):
            return False, clock, total
        clock += float(customer.get("service", 0) or 0)
        current = (customer["x"], customer["y"])
    leg = dist(current, depot)
    total += leg
    clock += leg / speed
    return True, clock, total


def _savings_routes(depot, customers, capacity, speed, start_time, use_windows):
    ids = sorted(customers)
    # Clark-Wright savings between customer pairs
    savings = []
    for i, a in enumerate(ids):
        for b in ids[i + 1 :]:
            pa = (customers[a]["x"], customers[a]["y"])
            pb = (customers[b]["x"], customers[b]["y"])
            saving = dist(depot, pa) + dist(depot, pb) - dist(pa, pb)
            savings.append((saving, a, b))
    savings.sort(reverse=True)
    routes = [[cid] for cid in ids]
    loads = {cid: float(customers[cid].get("demand", 1)) for cid in ids}

    def find_route(cid):
        for idx, route in enumerate(routes):
            if cid in route:
                return idx
        return None

    for _saving, a, b in savings:
        ra, rb = find_route(a), find_route(b)
        if ra is None or rb is None or ra == rb:
            continue
        route_a, route_b = routes[ra], routes[rb]
        if route_a[-1] != a and route_a[0] != a:
            continue
        if route_b[-1] != b and route_b[0] != b:
            continue
        if sum(loads[c] for c in route_a + route_b) > capacity:
            continue
        merged = list(route_a)
        tail_b = list(route_b)
        if merged[-1] != a:
            merged.reverse()
        if tail_b[0] != b:
            tail_b.reverse()
        candidate = merged + tail_b
        if use_windows:
            ok, _finish, _dist = _route_time_ok(candidate, depot, customers, speed, start_time)
            if not ok:
                continue
        routes = [r for i, r in enumerate(routes) if i not in {ra, rb}]
        routes.append(candidate)
    return routes


def solve_vrp(depot, customers, capacity=10, speed=1.0, start_time=0.0, use_windows=False):
    depot_pt = (float(depot[0]), float(depot[1]))
    cust = {}
    for cid, spec in (customers or {}).items():
        cust[str(cid)] = {
            "x": float(spec["x"]),
            "y": float(spec["y"]),
            "demand": float(spec.get("demand", 1)),
            "ready": float(spec.get("ready", 0) or 0),
            "due": spec.get("due"),
            "service": float(spec.get("service", 0) or 0),
        }
    routes = _savings_routes(
        depot_pt, cust, float(capacity), float(speed), float(start_time), use_windows
    )
    detailed = []
    total_distance = 0.0
    for route in routes:
        ok, finish, distance = _route_time_ok(
            route, depot_pt, cust, float(speed), float(start_time)
        )
        load = sum(cust[c]["demand"] for c in route)
        total_distance += distance
        detailed.append(
            {
                "customers": list(route),
                "load": load,
                "distance": round(distance, 6),
                "finish_time": round(finish, 6),
                "feasible": ok,
            }
        )
    return {
        "routes": detailed,
        "vehicle_count": len(routes),
        "total_distance": round(total_distance, 6),
        "served": sum(len(r) for r in routes),
    }
