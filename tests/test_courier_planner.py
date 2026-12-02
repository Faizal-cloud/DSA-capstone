import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from courier_planner import Parcel, build_graph, dijkstra, knapsack_select, merge_sort_parcels, nearest_neighbour_route


def test_merge_sort_orders_deadline_then_priority():
    parcels = [Parcel("b", "x", 1, 1, 2, 5), Parcel("a", "x", 1, 1, 1, 2), Parcel("c", "x", 1, 1, 2, 8)]
    assert [p.parcel_id for p in merge_sort_parcels(parcels)] == ["a", "c", "b"]


def test_knapsack_returns_optimal_priority_score():
    parcels = [Parcel("a", "x", 3, 1, 1, 5), Parcel("b", "x", 2, 1, 1, 4), Parcel("c", "x", 2, 1, 1, 4)]
    selected, score, _ = knapsack_select(parcels, 4)
    assert score == 8
    assert {p.parcel_id for p in selected} == {"b", "c"}


def test_dijkstra_finds_shortest_path():
    graph = {"A": {"B": 2, "C": 8}, "B": {"A": 2, "C": 3}, "C": {"A": 8, "B": 3}}
    distances, _ = dijkstra(graph, "A")
    assert distances["C"] == 5


def test_route_returns_to_depot():
    graph = {"Depot": {"A": 2, "B": 5}, "A": {"Depot": 2, "B": 2}, "B": {"Depot": 5, "A": 2}}
    route, distance = nearest_neighbour_route(graph, "Depot", ["A", "B"])
    assert route[0] == "Depot" and route[-1] == "Depot"
    assert distance == 9
