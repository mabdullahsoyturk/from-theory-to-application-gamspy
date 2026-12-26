"""Two-stage knapsack with random opponents (Modified 0-1 KP/main.py).

Example 14.2 of the book: opponents 1-4 are known, two of the opponents 5-8 show up afterwards, every pair with the
same probability. The value of perfect information follows from one knapsack per pair. The last model uses the other
split suggested in the text: opponents 1, 2, 3 and 8 first.
"""

from itertools import combinations

import gamspy as gp

OPPONENTS = {
    "1": (2, 5),
    "2": (5, 17),
    "3": (4, 15),
    "4": (5, 19),
    "5": (14, 55),
    "6": (2, 8),
    "7": (2, 8),
    "8": (7, 32),
}
LIFE = 16


def two_stage(first, pairs):
    """Expected coins if the opponents `first` are known and one of the pairs follows with equal probability."""
    m = gp.Container()
    o = gp.Set(m, "o", records=list(OPPONENTS), description="opponents")
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(1, len(pairs) + 1)], description="scenarios")
    known = gp.Set(m, "known", domain=o, records=list(first))
    shows = gp.Set(
        m, "shows", domain=[s, o], records=[(f"s{k}", name) for k, pair in enumerate(pairs, 1) for name in pair]
    )
    life = gp.Parameter(m, "life", domain=o, records=[(k, v[0]) for k, v in OPPONENTS.items()])
    coins = gp.Parameter(m, "coins", domain=o, records=[(k, v[1]) for k, v in OPPONENTS.items()])
    x = gp.Variable(m, "x", type="binary", domain=o, description="opponent is defeated in the first stage")
    y = gp.Variable(m, "y", type="binary", domain=[s, o], description="opponent is defeated in scenario s")
    survive = gp.Equation(m, "survive", domain=s)
    survive[s] = gp.Sum(known[o], life[o] * x[o]) + gp.Sum(shows[s, o], life[o] * y[s, o]) <= LIFE - 1
    expected = gp.Sum(known[o], coins[o] * x[o]) + gp.Sum(shows[s, o], coins[o] * y[s, o]) / len(pairs)
    model = gp.Model(m, "knapsack", equations=[survive], problem="MIP", sense="max", objective=expected)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    first = ["1", "2", "3", "4"]
    pairs = list(combinations(["5", "6", "7", "8"], 2))
    stochastic = two_stage(first, pairs)
    informed = [two_stage(first, [pair]) for pair in pairs]
    wait_and_see = sum(informed) / len(informed)
    return {
        "objective": stochastic,
        "wait_and_see": sorted(informed),
        "evpi": wait_and_see - stochastic,
        "first_stage_1238": two_stage(["1", "2", "3", "8"], list(combinations(["4", "5", "6", "7"], 2))),
    }


if __name__ == "__main__":
    print(solve())
