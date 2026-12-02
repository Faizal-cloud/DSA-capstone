"""Integrated courier-planning application.

The program combines four algorithms:
1. stable merge sort for deadline/priority ordering,
2. 0/1 knapsack dynamic programming for one-trip package selection,
3. Dijkstra's algorithm for customer-to-customer shortest paths, and
4. nearest-neighbour TSP approximation for a practical delivery tour.

Run ``python courier_planner.py demo`` for a complete trace, or ``--help``.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Parcel:
    parcel_id: str
    destination: str
    weight: int
    value: int
    deadline: int
    priority: int


@dataclass(frozen=True)
class Location:
    name: str
    x: float
    y: float


def load_dataset(path: Path) -> Tuple[List[Parcel], List[Location], List[Tuple[str, str, float]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    parcels = [Parcel(**item) for item in raw["parcels"]]
    locations = [Location(**item) for item in raw["locations"]]
    roads = [(item["from"], item["to"], float(item["distance"])) for item in raw["roads"]]
    return parcels, locations, roads


def merge_sort_parcels(parcels: Sequence[Parcel]) -> List[Parcel]:
    """Sort by earliest deadline, highest priority, then stable ID order."""
    if len(parcels) <= 1:
        return list(parcels)
    middle = len(parcels) // 2
    left = merge_sort_parcels(parcels[:middle])
    right = merge_sort_parcels(parcels[middle:])
    result: List[Parcel] = []
    left_index = right_index = 0
    while left_index < len(left) and right_index < len(right):
        left_key = (left[left_index].deadline, -left[left_index].priority, left[left_index].parcel_id)
        right_key = (right[right_index].deadline, -right[right_index].priority, right[right_index].parcel_id)
        if left_key <= right_key:
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1
    return result + left[left_index:] + right[right_index:]


def knapsack_select(parcels: Sequence[Parcel], capacity: int) -> Tuple[List[Parcel], int, List[List[int]]]:
    """Return a maximum-priority subset under an integer weight capacity."""
    n = len(parcels)
    table = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, parcel in enumerate(parcels, start=1):
        for remaining in range(capacity + 1):
            table[i][remaining] = table[i - 1][remaining]
            if parcel.weight <= remaining:
                table[i][remaining] = max(
                    table[i][remaining], table[i - 1][remaining - parcel.weight] + parcel.priority
                )
    selected: List[Parcel] = []
    remaining = capacity
    for i in range(n, 0, -1):
        if table[i][remaining] != table[i - 1][remaining]:
            selected.append(parcels[i - 1])
            remaining -= parcels[i - 1].weight
    selected.reverse()
    return selected, table[n][capacity], table


def build_graph(locations: Sequence[Location], roads: Sequence[Tuple[str, str, float]]) -> Dict[str, Dict[str, float]]:
    graph = {location.name: {} for location in locations}
    for source, target, distance in roads:
        if source not in graph or target not in graph:
            raise ValueError(f"Road references unknown location: {source} -> {target}")
        graph[source][target] = distance
        graph[target][source] = distance
    return graph


def dijkstra(graph: Dict[str, Dict[str, float]], start: str) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
    distances = {node: math.inf for node in graph}
    previous: Dict[str, Optional[str]] = {node: None for node in graph}
    distances[start] = 0.0
    unvisited = set(graph)
    while unvisited:
        current = min(unvisited, key=lambda node: distances[node])
        unvisited.remove(current)
        if distances[current] == math.inf:
            break
        for neighbour, weight in graph[current].items():
            candidate = distances[current] + weight
            if candidate < distances[neighbour]:
                distances[neighbour] = candidate
                previous[neighbour] = current
    return distances, previous


def shortest_path(graph: Dict[str, Dict[str, float]], start: str, end: str) -> Tuple[List[str], float]:
    distances, previous = dijkstra(graph, start)
    if distances[end] == math.inf:
        raise ValueError(f"No route from {start} to {end}")
    path: List[str] = []
    current: Optional[str] = end
    while current is not None:
        path.append(current)
        current = previous[current]
    return list(reversed(path)), distances[end]


def nearest_neighbour_route(graph: Dict[str, Dict[str, float]], start: str, stops: Iterable[str]) -> Tuple[List[str], float]:
    """Build a tour by repeatedly visiting the closest unvisited stop."""
    route = [start]
    total = 0.0
    current = start
    unvisited = set(stops) - {start}
    while unvisited:
        distances, _ = dijkstra(graph, current)
        next_stop = min(unvisited, key=lambda stop: (distances[stop], stop))
        path, distance = shortest_path(graph, current, next_stop)
        route.extend(path[1:])
        total += distance
        current = next_stop
        unvisited.remove(next_stop)
    if current != start:
        _, distance_home = shortest_path(graph, current, start)
        home_path, _ = shortest_path(graph, current, start)
        route.extend(home_path[1:])
        total += distance_home
    return route, total


def benchmark(seed: int = 7) -> List[Dict[str, float]]:
    """Measure the major steps on increasing synthetic parcel sets."""
    rng = random.Random(seed)
    rows: List[Dict[str, float]] = []
    for size in (10, 25, 50, 100, 200):
        parcels = [Parcel(f"P{i:03d}", "Depot", rng.randint(1, 20), 1, rng.randint(1, 30), rng.randint(1, 100)) for i in range(size)]
        start = time.perf_counter()
        merge_sort_parcels(parcels)
        sort_ms = (time.perf_counter() - start) * 1000
        start = time.perf_counter()
        knapsack_select(parcels, max(20, size // 2))
        knapsack_ms = (time.perf_counter() - start) * 1000
        rows.append({"size": size, "sort_ms": sort_ms, "knapsack_ms": knapsack_ms})
    return rows


def write_runtime_chart(rows: Sequence[Dict[str, float]], output: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        output.with_suffix(".csv").write_text("size,sort_ms,knapsack_ms\n" + "\n".join(f"{r['size']},{r['sort_ms']:.4f},{r['knapsack_ms']:.4f}" for r in rows), encoding="utf-8")
        return
    sizes = [row["size"] for row in rows]
    plt.figure(figsize=(8, 4.5))
    plt.plot(sizes, [row["sort_ms"] for row in rows], marker="o", label="Merge sort")
    plt.plot(sizes, [row["knapsack_ms"] for row in rows], marker="o", label="0/1 knapsack")
    plt.xlabel("Number of parcels")
    plt.ylabel("Runtime (milliseconds)")
    plt.title("Courier planner runtime comparison")
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output, dpi=160)
    plt.close()


def run_demo(dataset: Path, chart: Path) -> None:
    parcels, locations, roads = load_dataset(dataset)
    ordered = merge_sort_parcels(parcels)
    selected, score, table = knapsack_select(ordered, capacity=15)
    graph = build_graph(locations, roads)
    route, distance = nearest_neighbour_route(graph, "Depot", [parcel.destination for parcel in selected])
    print("COURIER PLANNER DEMO")
    print("=" * 72)
    print("1. PRIORITIZED PARCELS (merge sort)")
    for parcel in ordered:
        print(f"  {parcel.parcel_id}: {parcel.destination:<12} deadline={parcel.deadline:>2} priority={parcel.priority:>2} weight={parcel.weight}")
    print(f"\n2. PACKING PLAN (0/1 knapsack, capacity=15, DP table={len(table)}x{len(table[0])})")
    print("  Selected:", ", ".join(parcel.parcel_id for parcel in selected))
    print(f"  Total weight: {sum(parcel.weight for parcel in selected)} | Priority score: {score}")
    print("\n3. DELIVERY ROUTE (Dijkstra + nearest-neighbour)")
    print("  Route:", " -> ".join(route))
    print(f"  Total route length: {distance:.1f} km")
    rows = benchmark()
    write_runtime_chart(rows, chart)
    print("\n4. PERFORMANCE TEST")
    for row in rows:
        print(f"  n={int(row['size']):>3}: sort={row['sort_ms']:.3f} ms, knapsack={row['knapsack_ms']:.3f} ms")
    print(f"  Runtime chart: {chart}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Integrated courier planning application")
    parser.add_argument("command", nargs="?", choices=("demo", "benchmark"), default="demo")
    parser.add_argument("--dataset", type=Path, default=Path("data/sample_dataset.json"))
    parser.add_argument("--chart", type=Path, default=Path("artifacts/runtime_chart.png"))
    args = parser.parse_args()
    args.chart.parent.mkdir(parents=True, exist_ok=True)
    if args.command == "demo":
        run_demo(args.dataset, args.chart)
    else:
        for row in benchmark():
            print(row)


if __name__ == "__main__":
    main()
