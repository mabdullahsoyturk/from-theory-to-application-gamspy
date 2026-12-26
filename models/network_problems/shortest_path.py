"""Shortest path from Texas to North Carolina (Shortest Path (SP) Problem/main.ipynb).

Example 12.6 of the book. Roads can be used in both directions.
"""

from _flow import minimum_cost_flow, path

DISTANCE = {
    ("TX", "AK"): 446,
    ("TX", "LA"): 432,
    ("AK", "LA"): 343,
    ("AK", "TN"): 347,
    ("AK", "AL"): 463,
    ("LA", "TN"): 587,
    ("LA", "AL"): 365,
    ("TN", "NC"): 539,
    ("AL", "TN"): 281,
    ("AL", "NC"): 569,
}


def solve():
    arcs = {arc: (km, None) for (a, b), km in DISTANCE.items() for arc in ((a, b), (b, a))}
    supply = {"TX": 1, "AK": 0, "LA": 0, "TN": 0, "AL": 0, "NC": -1}
    distance, flow = minimum_cost_flow(arcs, supply, binary=True)
    return {"objective": distance, "path": path(flow, "TX")}


if __name__ == "__main__":
    print(solve())
