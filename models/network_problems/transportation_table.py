"""Balanced transportation problem of the table layout example (Table 12.1 of the book)."""

import gamspy as gp

COST = [[5, 3, 8, 9], [6, 4, 5, 3], [9, 8, 7, 6]]
SUPPLY = [40, 50, 60]
DEMAND = [30, 35, 40, 45]


def solve():
    m = gp.Container()
    sources, destinations = ["S1", "S2", "S3"], ["D1", "D2", "D3", "D4"]
    s = gp.Set(m, "s", records=sources)
    d = gp.Set(m, "d", records=destinations)
    cost = gp.Parameter(
        m,
        "cost",
        domain=[s, d],
        records=[(a, b, COST[i][j]) for i, a in enumerate(sources) for j, b in enumerate(destinations)],
    )
    supply = gp.Parameter(m, "supply", domain=s, records=list(zip(sources, SUPPLY)))
    demand = gp.Parameter(m, "demand", domain=d, records=list(zip(destinations, DEMAND)))
    x = gp.Variable(m, "x", type="positive", domain=[s, d], description="amount shipped")
    ship = gp.Equation(m, "ship", domain=s)
    ship[s] = gp.Sum(d, x[s, d]) == supply[s]
    receive = gp.Equation(m, "receive", domain=d)
    receive[d] = gp.Sum(s, x[s, d]) == demand[d]
    model = gp.Model(
        m,
        "transport",
        equations=[ship, receive],
        problem="LP",
        sense="min",
        objective=gp.Sum([s, d], cost[s, d] * x[s, d]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
