"""Cutting stock with column generation (Cutting Stock Problem/cutting_stock_example.py).

The relaxed master problem and the pricing knapsack alternate until no pattern has a negative reduced cost. The
integer master over the generated patterns gives the final plan.
"""

import gamspy as gp

ROLL = 9
LENGTH = [2, 3, 4, 5, 6, 7, 8]
DEMAND = [4, 2, 6, 6, 2, 2, 2]


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=[f"p{k}" for k in range(1, 101)], description="cutting patterns")
    active = gp.Set(m, "active", domain=p, description="generated patterns")
    names = [str(length) for length in LENGTH]
    i = gp.Set(m, "i", records=names, description="lengths")
    length = gp.Parameter(m, "length", domain=i, records=list(zip(names, LENGTH)))
    demand = gp.Parameter(m, "demand", domain=i, records=list(zip(names, DEMAND)))
    cut = gp.Parameter(m, "cut", domain=[i, p], description="pieces of length i in pattern p")
    price = gp.Parameter(m, "price", domain=i, description="dual values of the demand")

    x = gp.Variable(m, "x", type="integer", domain=p, description="rolls cut with pattern p")
    x.up[p] = 30
    cover = gp.Equation(m, "cover", domain=i)
    cover[i] = gp.Sum(active[p], cut[i, p] * x[p]) >= demand[i]
    rolls = gp.Sum(active[p], x[p])
    relaxed = gp.Model(m, "relaxed", equations=[cover], problem="RMIP", sense="min", objective=rolls)
    master = gp.Model(m, "master", equations=[cover], problem="MIP", sense="min", objective=rolls)

    y = gp.Variable(m, "y", type="integer", domain=i, description="pieces in the new pattern")
    y.up[i] = demand[i]
    fits = gp.Equation(m, "fits")
    fits[...] = gp.Sum(i, length[i] * y[i]) <= ROLL
    pricing = gp.Model(
        m, "pricing", equations=[fits], problem="MIP", sense="min", objective=1 - gp.Sum(i, price[i] * y[i])
    )

    patterns = [{name: ROLL // int(name)} for name in names]
    added = 0
    while True:
        for pattern in patterns:
            added += 1
            active[f"p{added}"] = True
            for name, pieces in pattern.items():
                cut[name, f"p{added}"] = pieces
        relaxed.solve()
        assert relaxed.status == gp.ModelStatus.OptimalGlobal
        price[i] = cover.m[i]
        pricing.solve(options=gp.Options(relative_optimality_gap=0))
        assert pricing.status == gp.ModelStatus.OptimalGlobal
        if pricing.objective_value > -1e-6:
            break
        patterns = [{name: round(level) for name, level in y.toDict().items() if level > 0.5}]

    bound = relaxed.objective_value
    master.solve(options=gp.Options(relative_optimality_gap=0))
    assert master.status == gp.ModelStatus.OptimalGlobal
    return {"objective": master.objective_value, "relaxation": bound, "patterns": added}


if __name__ == "__main__":
    print(solve())
