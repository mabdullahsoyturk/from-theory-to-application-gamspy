"""Two aircraft types with fixed costs and a shared assembly capacity (Example 4.7 of the book)."""

import gamspy as gp

PROFIT = {"A1": 110, "A2": 340}
FIXED = {"A1": 1000, "A2": 5000}
MOST = {"A1": 90, "A2": 60}
TOTAL = 120


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(PROFIT), description="aircraft types")
    profit = gp.Parameter(m, "profit", domain=i, records=list(PROFIT.items()))
    fixed = gp.Parameter(m, "fixed", domain=i, records=list(FIXED.items()))
    most = gp.Parameter(m, "most", domain=i, records=list(MOST.items()))
    x = gp.Variable(m, "x", type="integer", domain=i, description="aircraft produced")
    x.up[i] = most[i]
    y = gp.Variable(m, "y", type="binary", domain=i, description="type is produced")

    activation = gp.Equation(m, "activation", domain=i)
    activation[i] = x[i] <= most[i] * y[i]
    assembly = gp.Equation(m, "assembly")
    assembly[...] = gp.Sum(i, x[i]) <= TOTAL

    model = gp.Model(
        m,
        "aircraft",
        equations=[activation, assembly],
        problem="MIP",
        sense="max",
        objective=gp.Sum(i, profit[i] * x[i] - fixed[i] * y[i]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "production": x.toDict()}


if __name__ == "__main__":
    print(solve())
