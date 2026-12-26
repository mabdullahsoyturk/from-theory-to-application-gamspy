"""Two fertilizers from two raw materials with a demand limit (Example 4.1 of the book)."""

import gamspy as gp

PROFIT = {"F1": 50, "F2": 15}
USE = {("M1", "F1"): 2, ("M1", "F2"): 1, ("M2", "F1"): 1, ("M2", "F2"): 1}  # tons of material per ton of fertilizer
STOCK = {"M1": 1500, "M2": 1200}
DEMAND = {"F1": 500}


def solve():
    m = gp.Container()
    f = gp.Set(m, "f", records=list(PROFIT), description="fertilizers")
    r = gp.Set(m, "r", records=list(STOCK), description="raw materials")
    profit = gp.Parameter(m, "profit", domain=f, records=list(PROFIT.items()))
    use = gp.Parameter(m, "use", domain=[r, f], records=[(*key, v) for key, v in USE.items()])
    stock = gp.Parameter(m, "stock", domain=r, records=list(STOCK.items()))
    x = gp.Variable(m, "x", type="positive", domain=f, description="tons produced")
    for name, limit in DEMAND.items():
        x.up[name] = limit

    material = gp.Equation(m, "material", domain=r)
    material[r] = gp.Sum(f, use[r, f] * x[f]) <= stock[r]

    model = gp.Model(
        m, "fertilizer", equations=[material], problem="LP", sense="max", objective=gp.Sum(f, profit[f] * x[f])
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "production": x.toDict()}


if __name__ == "__main__":
    print(solve())
