"""Two-stage procurement of resources (Procurement 0f Resources/main.ipynb).

Example 14.1 of the book: resources are bought before the demand is known. The stochastic program is compared with
the plan for the average demand (value of the stochastic solution, VSS) and with perfect information (EVPI).
"""

import gamspy as gp

RESOURCES, PRODUCTS = ["R1", "R2", "R3"], ["A", "B", "C"]
USE = [[3, 1, 4], [2, 2, 2], [4, 2, 0]]  # resource x product
COST = {"R1": 3, "R2": 2, "R3": 1}
REVENUE = {"A": 25, "B": 20, "C": 10}
PROBABILITY = {"s1": 0.5, "s2": 0.4, "s3": 0.1}
DEMAND = {"s1": (40, 30, 10), "s2": (30, 20, 0), "s3": (10, 30, 50)}


def plan(probability, demand, bought=None):
    """Return the expected profit and the purchases; `bought` fixes the first stage."""
    m = gp.Container()
    r = gp.Set(m, "r", records=RESOURCES, description="resources")
    p = gp.Set(m, "p", records=PRODUCTS, description="products")
    s = gp.Set(m, "s", records=list(probability), description="scenarios")
    use = gp.Parameter(
        m,
        "use",
        domain=[r, p],
        records=[(a, b, USE[i][j]) for i, a in enumerate(RESOURCES) for j, b in enumerate(PRODUCTS)],
    )
    cost = gp.Parameter(m, "cost", domain=r, records=list(COST.items()))
    revenue = gp.Parameter(m, "revenue", domain=p, records=list(REVENUE.items()))
    prob = gp.Parameter(m, "prob", domain=s, records=list(probability.items()))
    x = gp.Variable(m, "x", type="positive", domain=r, description="amount bought")
    y = gp.Variable(m, "y", type="positive", domain=[p, s], description="amount produced")
    for name, row in demand.items():
        for product, limit in zip(PRODUCTS, row):
            y.up[product, name] = limit
    if bought:
        for name, amount in bought.items():
            x.fx[name] = amount
    available = gp.Equation(m, "available", domain=[r, s])
    available[r, s] = gp.Sum(p, use[r, p] * y[p, s]) <= x[r]
    profit = gp.Sum([s, p], prob[s] * revenue[p] * y[p, s]) - gp.Sum(r, cost[r] * x[r])
    model = gp.Model(m, "procurement", equations=[available], problem="LP", sense="max", objective=profit)
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, x.toDict()


def solve():
    stochastic, purchases = plan(PROBABILITY, DEMAND)
    average = tuple(sum(PROBABILITY[s] * DEMAND[s][k] for s in DEMAND) for k in range(3))
    deterministic, mean_plan = plan({"mean": 1}, {"mean": average})
    fixed = {s: plan({s: 1}, {s: DEMAND[s]}, bought=mean_plan)[0] for s in DEMAND}
    informed = {s: plan({s: 1}, {s: DEMAND[s]})[0] for s in DEMAND}
    expected_fixed = sum(PROBABILITY[s] * fixed[s] for s in DEMAND)
    wait_and_see = sum(PROBABILITY[s] * informed[s] for s in DEMAND)
    return {
        "objective": stochastic,
        "purchases": purchases,
        "deterministic": deterministic,
        "deterministic_purchases": mean_plan,
        "profit_with_deterministic_plan": fixed,
        "wait_and_see": informed,
        "vss": stochastic - expected_fixed,
        "evpi": wait_and_see - stochastic,
    }


if __name__ == "__main__":
    print(solve())
