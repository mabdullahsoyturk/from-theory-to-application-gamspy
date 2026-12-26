"""Fleet of two truck types, for several values of the first objective coefficient (Example 6.1 of the book).

Thousands of customers per truck are 2 and 5, with availability and budget limits. Section 6.1 raises the first
coefficient to 4; with 15/4 (Section 6.5) the objective is parallel to the budget and the optimum is not unique.
"""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["small", "large"], description="truck types")
    customers = gp.Parameter(m, "customers", domain=i, records=[("small", 2), ("large", 5)])
    price = gp.Parameter(m, "price", domain=i, records=[("small", 3), ("large", 4)])
    x = gp.Variable(m, "x", type="positive", domain=i, description="trucks purchased")
    x.up["small"] = 8
    x.up["large"] = 6

    budget = gp.Equation(m, "budget")
    budget[...] = gp.Sum(i, price[i] * x[i]) <= 36

    model = gp.Model(
        m, "trucks", equations=[budget], problem="LP", sense="max", objective=gp.Sum(i, customers[i] * x[i])
    )
    result = {}
    for coefficient in (2, 4, 15 / 4):
        customers["small"] = coefficient
        model.solve()
        assert model.status == gp.ModelStatus.OptimalGlobal
        result[str(coefficient)] = {"customers": model.objective_value, "trucks": list(x.toDict().values())}
    return {
        "objective": result["2"]["customers"],
        "trucks": result["2"]["trucks"],
        "coefficient_4": result["4"]["customers"],
        "trucks_coefficient_4": result["4"]["trucks"],
        "coefficient_15/4": result["3.75"]["customers"],
    }


if __name__ == "__main__":
    print(solve())
