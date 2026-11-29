import heapq
import json
import random
import time
from pathlib import Path


def merge_sort(items, key=lambda item: item):
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    result = []
    left_index = right_index = 0

    while left_index < len(left) and right_index < len(right):
        if key(left[left_index]) <= key(right[right_index]):
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    result.extend(left[left_index:])
    result.extend(right[right_index:])
    return result


def knapsack(parcels, capacity):
    count = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(count + 1)]

    for i, parcel in enumerate(parcels, start=1):
        weight = parcel["weight"]
        value = parcel["priority"]
        for current_capacity in range(capacity + 1):
            dp[i][current_capacity] = dp[i - 1][current_capacity]
            if weight <= current_capacity:
                candidate = dp[i - 1][current_capacity - weight] + value
                dp[i][current_capacity] = max(dp[i][current_capacity], candidate)

    selected = []
    current_capacity = capacity
    for i in range(count, 0, -1):
        if dp[i][current_capacity] != dp[i - 1][current_capacity]:
            parcel = parcels[i - 1]
            selected.append(parcel)
            current_capacity -= parcel["weight"]

    selected.reverse()
    selected_weight = sum(parcel["weight"] for parcel in selected)
    return dp, selected, dp[count][capacity], selected_weight


def dijkstra(graph, start):
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}
    distances[start] = 0
    queue = [(0, start)]

    while queue:
        distance, node = heapq.heappop(queue)
        if distance != distances[node]:
            continue
        for neighbor, edge_weight in graph[node].items():
            candidate = distance + edge_weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = node
                heapq.heappush(queue, (candidate, neighbor))

    return distances, previous


def shortest_path(graph, start, destination):
    distances, previous = dijkstra(graph, start)
    if distances[destination] == float("inf"):
        return None, float("inf")

    path = []
    node = destination
    while node is not None:
        path.append(node)
        node = previous[node]
    path.reverse()
    return path, distances[destination]


def nearest_neighbor_route(graph, depot, destinations):
    if not destinations:
        return [depot], 0

    unvisited = set(destinations)
    route = [depot]
    current = depot
    total_distance = 0

    while unvisited:
        distances, _ = dijkstra(graph, current)
        reachable = [
            (distances[node], node)
            for node in unvisited
            if distances[node] != float("inf")
        ]
        if not reachable:
            return None, float("inf")

        next_distance, next_node = min(reachable)
        route.append(next_node)
        total_distance += next_distance
        unvisited.remove(next_node)
        current = next_node

    return_distance = shortest_path(graph, current, depot)[1]
    if return_distance == float("inf"):
        return None, float("inf")

    route.append(depot)
    total_distance += return_distance
    return route, total_distance


def create_random_graph(point_count, seed=42):
    if point_count < 2:
        return {"D0": {}}
    random.seed(seed)
    graph = {f"D{i}": {} for i in range(point_count)}

    for i in range(point_count):
        for j in range(i + 1, point_count):
            weight = random.randint(1, 30)
            graph[f"D{i}"][f"D{j}"] = weight
            graph[f"D{j}"][f"D{i}"] = weight
    return graph


def benchmark(graph, parcels, capacity, destination_count):
    timings = {}

    start = time.perf_counter()
    sorted_parcels = merge_sort(
        parcels,
        key=lambda parcel: (-parcel["priority"], parcel["deadline"])
    )
    timings["merge_sort_seconds"] = time.perf_counter() - start

    start = time.perf_counter()
    knapsack(sorted_parcels, capacity)
    timings["knapsack_seconds"] = time.perf_counter() - start

    start = time.perf_counter()
    destinations = list(graph)[1:destination_count + 1]
    nearest_neighbor_route(graph, "D0", destinations)
    timings["route_seconds"] = time.perf_counter() - start

    start = time.perf_counter()
    dijkstra(graph, "D0")
    timings["dijkstra_seconds"] = time.perf_counter() - start
    return timings


def plan_courier(data):
    graph = data["graph"]
    depot = data["depot"]
    capacity = data["trip_capacity"]
    parcels = data["parcels"]

    sorted_parcels = merge_sort(
        parcels,
        key=lambda parcel: (-parcel["priority"], parcel["deadline"])
    )
    dp, selected, priority_value, selected_weight = knapsack(
        sorted_parcels,
        capacity
    )
    destinations = sorted({
        parcel["delivery_point"]
        for parcel in selected
        if parcel["delivery_point"] in graph
    })
    route, route_length = nearest_neighbor_route(graph, depot, destinations)

    return {
        "sorted_parcels": sorted_parcels,
        "packing": {
            "capacity": capacity,
            "selected_parcels": selected,
            "selected_ids": [parcel["id"] for parcel in selected],
            "selected_weight": selected_weight,
            "remaining_capacity": capacity - selected_weight,
            "maximum_priority": priority_value,
            "dp_final_row": dp[-1]
        },
        "route": {
            "sequence": route,
            "length": route_length,
            "destinations": destinations
        }
    }


def load_data(path):
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Plan courier parcel packing and an approximate delivery route."
    )
    parser.add_argument(
        "data",
        nargs="?",
        default="sample_data.json",
        help="Path to the courier JSON dataset"
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Print runtimes for sample graph and parcel sizes"
    )
    args = parser.parse_args()

    data = load_data(args.data)
    result = plan_courier(data)
    print(json.dumps(result, indent=2))

    if args.benchmark:
        print("\nBenchmark results:")
        benchmarks = [
            (10, 100),
            (50, 500),
            (100, 1000)
        ]
        for point_count, parcel_count in benchmarks:
            graph = create_random_graph(point_count)
            parcels = [
                {
                    "id": f"P{i}",
                    "weight": (i % 12) + 1,
                    "priority": (i % 20) + 1,
                    "deadline": i % 7
                }
                for i in range(parcel_count)
            ]
            timings = benchmark(graph, parcels, 100, min(point_count - 1, 20))
            print(point_count, parcel_count, json.dumps(timings))


if __name__ == "__main__":
    main()
