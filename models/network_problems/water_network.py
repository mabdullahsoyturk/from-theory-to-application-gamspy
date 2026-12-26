"""Water network with two sources and one sink (Multiple Source Multiple Sink MCF/main.ipynb).

Example 12.4 of the book.
"""

from _flow import minimum_cost_flow

SUPPLY = {"1": 10, "2": 0, "3": 5, "4": 0, "5": 0, "6": -15}
PIPES = {  # cost, capacity
    ("1", "2"): (3, 8),
    ("1", "3"): (5, 6),
    ("2", "3"): (2, 5),
    ("2", "4"): (4, 5),
    ("3", "2"): (10, 7),
    ("3", "4"): (8, 10),
    ("3", "5"): (5, 4),
    ("4", "5"): (3, 8),
    ("4", "6"): (3, 5),
    ("5", "6"): (7, 10),
}


def solve():
    cost, _ = minimum_cost_flow(PIPES, SUPPLY)
    return {"objective": cost}


if __name__ == "__main__":
    print(solve())
