"""Knapsack with eight opponents, as a 0-1 and as a bounded problem (Example 10.1 of the book).

Opponents 6 and 7 are identical, so the bounded version has seven types, one of them available twice.
"""

import gamspy as gp

COINS = [5, 17, 15, 19, 55, 8, 8, 32]
LIFE = [2, 5, 4, 5, 14, 2, 2, 7]
CAPACITY = 15


def knapsack(value, weight, available):
    m = gp.Container()
    items = [str(k) for k in range(1, len(value) + 1)]
    i = gp.Set(m, "i", records=items, description="opponents")
    v = gp.Parameter(m, "v", domain=i, records=list(zip(items, value)), description="coins")
    w = gp.Parameter(m, "w", domain=i, records=list(zip(items, weight)), description="life points")
    number = gp.Parameter(m, "number", domain=i, records=list(zip(items, available)))
    x = gp.Variable(m, "x", type="integer", domain=i, description="opponents defeated")
    x.up[i] = number[i]
    capacity = gp.Equation(m, "capacity")
    capacity[...] = gp.Sum(i, w[i] * x[i]) <= CAPACITY
    model = gp.Model(m, "knapsack", equations=[capacity], problem="MIP", sense="max", objective=gp.Sum(i, v[i] * x[i]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, [int(k) for k, level in x.toDict().items() if level > 0.5]


def solve():
    coins, defeated = knapsack(COINS, LIFE, [1] * 8)
    types = [0, 1, 2, 3, 4, 5, 7]
    bounded, _ = knapsack([COINS[k] for k in types], [LIFE[k] for k in types], [1, 1, 1, 1, 1, 2, 1])
    return {"objective": coins, "defeated": defeated, "bounded": bounded}


if __name__ == "__main__":
    print(solve())
