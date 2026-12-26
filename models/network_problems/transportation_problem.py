"""Transportation problem with supply and demand ranges (Transportation Problem (TP)/main.ipynb).

Section 12.1 of the book. The second solve is the balanced form of Table 12.2: the lower limits become fixed demands
and a dummy destination takes the supply that is left over.
"""

import gamspy as gp

COST = {(1, 1): 20, (1, 2): 11, (1, 3): 10, (2, 1): 14, (2, 3): 13, (2, 4): 13, (3, 2): 12, (3, 3): 11, (3, 4): 20}
SUPPLY = {1: (10, 50), 2: (10, 80), 3: (10, 60)}
DEMAND = {1: (50, 50), 2: (10, 40), 3: (70, 70), 4: (10, 50)}


def transport(cost, supply, demand):
    m = gp.Container()
    s = gp.Set(m, "s", records=[f"s{k}" for k in supply], description="sources")
    d = gp.Set(m, "d", records=[f"d{k}" for k in demand], description="destinations")
    route = gp.Set(m, "route", domain=[s, d], records=[(f"s{a}", f"d{b}") for a, b in cost])
    c = gp.Parameter(m, "c", domain=[s, d], records=[(f"s{a}", f"d{b}", v) for (a, b), v in cost.items()])
    supply_min = gp.Parameter(m, "supply_min", domain=s, records=[(f"s{k}", v[0]) for k, v in supply.items()])
    supply_max = gp.Parameter(m, "supply_max", domain=s, records=[(f"s{k}", v[1]) for k, v in supply.items()])
    demand_min = gp.Parameter(m, "demand_min", domain=d, records=[(f"d{k}", v[0]) for k, v in demand.items()])
    demand_max = gp.Parameter(m, "demand_max", domain=d, records=[(f"d{k}", v[1]) for k, v in demand.items()])
    x = gp.Variable(m, "x", type="positive", domain=[s, d], description="amount shipped")

    ship_min = gp.Equation(m, "ship_min", domain=s)
    ship_min[s] = gp.Sum(route[s, d], x[s, d]) >= supply_min[s]
    ship_max = gp.Equation(m, "ship_max", domain=s)
    ship_max[s] = gp.Sum(route[s, d], x[s, d]) <= supply_max[s]
    receive_min = gp.Equation(m, "receive_min", domain=d)
    receive_min[d] = gp.Sum(route[s, d], x[s, d]) >= demand_min[d]
    receive_max = gp.Equation(m, "receive_max", domain=d)
    receive_max[d] = gp.Sum(route[s, d], x[s, d]) <= demand_max[d]

    model = gp.Model(
        m,
        "transport",
        equations=m.getEquations(),
        problem="LP",
        sense="min",
        objective=gp.Sum(route, c[route] * x[route]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    cost = transport(COST, SUPPLY, DEMAND)
    supply = {k: (high, high) for k, (_, high) in SUPPLY.items()}
    demand = {k: (low, low) for k, (low, _) in DEMAND.items()}
    surplus = sum(high for _, high in SUPPLY.values()) - sum(low for low, _ in DEMAND.values())
    balanced = transport({**COST, **{(k, 5): 0 for k in SUPPLY}}, supply, {**demand, 5: (surplus, surplus)})
    return {"objective": cost, "balanced": balanced}


if __name__ == "__main__":
    print(solve())
