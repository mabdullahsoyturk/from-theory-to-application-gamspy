"""Minimum cost flow (Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb, first model).

Two supply and two demand nodes.
"""

from _flow import minimum_cost_flow

SUPPLY = {"S": 5, "B": 2, "C": 0, "D": -2, "T": -5}
ARCS = {  # cost, capacity
    ("S", "B"): (1, 4),
    ("S", "C"): (2, 5),
    ("B", "C"): (3, 3),
    ("B", "D"): (1, 1),
    ("C", "D"): (2, 6),
    ("C", "T"): (4, 5),
    ("D", "T"): (3, 2),
}


def solve():
    cost, _ = minimum_cost_flow(ARCS, SUPPLY)
    return {"objective": cost}


if __name__ == "__main__":
    print(solve())
