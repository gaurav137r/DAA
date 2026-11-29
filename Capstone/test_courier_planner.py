import unittest
from courier_planner import (
    dijkstra,
    knapsack,
    merge_sort,
    nearest_neighbor_route,
    shortest_path,
)


class CourierPlannerTests(unittest.TestCase):
    def test_merge_sort_orders_priorities_and_deadlines(self):
        parcels = [
            {"id": "A", "priority": 5, "deadline": 3},
            {"id": "B", "priority": 9, "deadline": 4},
            {"id": "C", "priority": 9, "deadline": 1},
        ]
        result = merge_sort(
            parcels,
            key=lambda parcel: (-parcel["priority"], parcel["deadline"]),
        )
        self.assertEqual([parcel["id"] for parcel in result], ["C", "B", "A"])

    def test_knapsack_returns_optimal_parcels_and_weight(self):
        parcels = [
            {"id": "A", "weight": 2, "priority": 3},
            {"id": "B", "weight": 3, "priority": 4},
            {"id": "C", "weight": 4, "priority": 5},
        ]
        dp, selected, value, weight = knapsack(parcels, 5)
        self.assertEqual(value, 7)
        self.assertEqual(weight, 5)
        self.assertEqual({parcel["id"] for parcel in selected}, {"A", "B"})
        self.assertEqual(dp[3][5], 7)

    def test_dijkstra_finds_shortest_distance_and_path(self):
        graph = {
            "A": {"B": 1, "C": 5},
            "B": {"A": 1, "C": 1, "D": 2},
            "C": {"A": 5, "B": 1, "D": 1},
            "D": {"B": 2, "C": 1},
        }
        path, distance = shortest_path(graph, "A", "D")
        self.assertEqual(path, ["A", "B", "D"])
        self.assertEqual(distance, 3)

    def test_nearest_neighbor_returns_closed_route(self):
        graph = {
            "D0": {"D1": 2, "D2": 5},
            "D1": {"D0": 2, "D2": 1},
            "D2": {"D0": 5, "D1": 1},
        }
        route, distance = nearest_neighbor_route(graph, "D0", ["D1", "D2"])
        self.assertEqual(route, ["D0", "D1", "D2", "D0"])
        self.assertEqual(distance, 6)


if __name__ == "__main__":
    unittest.main()
