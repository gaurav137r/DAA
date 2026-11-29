# DAA Capstone: Intelligent Courier Planning System

This Python prototype combines parcel sorting, dynamic programming, graph shortest paths, and an approximate traveling-salesperson route.

## Problem design

Each parcel contains:

- `id`: unique parcel identifier
- `weight`: integer capacity usage
- `priority`: value used by knapsack optimization
- `deadline`: sorting criterion
- `delivery_point`: graph node receiving the parcel

The graph is an undirected weighted adjacency list. Example:

```json
"D0": {"D1": 4, "D2": 8}
```

The system uses:

1. Merge Sort to order parcels by priority, then deadline.
2. 0/1 Dynamic Programming to choose the highest-priority set within trip capacity.
3. Dijkstra's Algorithm to calculate shortest paths between nodes.
4. Nearest-Neighbor TSP approximation to produce a practical route starting and ending at the depot.

## Run

```sh
cd DAA/Capstone
python courier_planner.py
python courier_planner.py sample_data.json --benchmark
python -m unittest test_courier_planner.py
```

## Output evidence

The CLI prints:

- Deadline/priority-sorted parcel list
- Full DP final row
- Selected parcel IDs
- Selected weight and unused capacity
- Approximate route sequence
- Estimated route length

## Algorithms and suitability

- Merge Sort: stable and predictable, with O(n log n) time and O(n) auxiliary space.
- 0/1 Knapsack: exact optimization with O(nC) time and O(nC) DP storage.
- Dijkstra: shortest paths for non-negative graph edge weights in O((V + E) log V) with a heap.
- Nearest-neighbor TSP: fast approximation in O(V^2 log V) for this implementation, although it may not be globally optimal.

## Testing and complexity

Run the benchmark for 10/100, 50/500, and 100/1000 graph/parcel combinations. Record execution times for the merge sort, knapsack, Dijkstra, and route phases. Larger values for nodes and capacity can increase runtime and memory usage.

Future improvements include 2-opt route refinement, memoized shortest-pair distances, capacity-aware deadlines, and multi-vehicle routing.
