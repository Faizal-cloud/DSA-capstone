# Courier Planner — Integrated DSA Capstone

An end-to-end Python application for planning one courier delivery trip. It integrates parcel prioritization, capacity-constrained package selection, shortest-path calculation, route planning, and runtime comparison.

## Assignment coverage

| Phase | Implementation | Evidence |
|---|---|---|
| 1. Design and planning | `Parcel`, `Location`, JSON graph, algorithm notes below | This README and the data model |
| 2. Prioritization and box filling | `merge_sort_parcels`, `knapsack_select` | Console trace and DP dimensions |
| 3. Route maker and graph processing | `dijkstra`, `shortest_path`, `nearest_neighbour_route` | Route sequence and km total |
| 4. Performance testing | `benchmark`, generated chart | `artifacts/runtime_chart.png` |
| 5. Demonstration | One-command demo and tests | This README, output trace, sample dataset |

## Run it

```powershell
python courier_planner.py demo
python -m unittest discover -s tests -v
```

The demo prints the sorted parcels, selected package set, route, and timings. It writes a runtime chart to `artifacts/runtime_chart.png` when matplotlib is installed; otherwise it writes a CSV fallback. Install the optional plotting dependency with `python -m pip install -r requirements.txt`.

## Design decisions

1. Parcels are sorted by ascending deadline, then descending priority. Merge sort gives predictable `O(n log n)` time and does not depend on Python's built-in sort.
2. The packing problem is modelled as 0/1 knapsack. Weight is the capacity cost and priority is the objective. The DP table is `O(nC)` time and space, where `C` is the integer vehicle capacity.
3. Roads are undirected, positive-weight edges. Dijkstra's algorithm computes shortest paths. The nearest-neighbour heuristic repeatedly chooses the closest unvisited selected destination, then returns to the depot. It is fast and easy to explain, but it is an approximation rather than a guaranteed optimal TSP solution.
4. Benchmark values vary by machine and run. They are evidence of relative growth, not universal performance claims.

## Data format

Edit `data/sample_dataset.json` to add parcels, locations, or roads. Parcel `destination` names must match graph location names. Road distances must be non-negative.

## Complexity summary

| Component | Time | Space |
|---|---:|---:|
| Merge sort | `O(n log n)` | `O(n)` |
| 0/1 knapsack | `O(nC)` | `O(nC)` |
| Dijkstra (array selection) | `O(V² + E)` | `O(V)` |
| Nearest-neighbour tour | `O(k(V² + E))` | `O(V)` |

## Suggested demonstration flow

Run the demo, show the sorted list and DP packing result, explain why each route leg is shortest, and open the generated chart. Then run the tests to show correctness on small deterministic cases.

## Attribution and Maintenance

- **Original project:** [Andy3602/Algorithm-Capstone](https://github.com/Andy3602/Algorithm-Capstone), originally created by **Andy3602** (core application in `courier_planner.py`, `data/sample_dataset.json`, `tests/test_courier_planner.py`, `requirements.txt`, `.gitignore`, and the base documentation).
- **Continuation & future work:** Maintained and extended under **Faizal-cloud** with permission from **Andy3602**. Additions outside the original upstream repository—such as `Courier_Planner_Report.pdf` and subsequent updates in this repository—represent contributions by **Faizal-cloud**, distinct from the original codebase.
- **Permissions:** No open-source license file is attached to the original repository; this continuation is published with explicit permission from the original creator.
