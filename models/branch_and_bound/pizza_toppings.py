"""Pizza toppings within a budget, solved by branch and bound (Codes/Branch & Bound (BB)/main.ipynb, Example 7.1).

The notebook solves the relaxations of a hand-built tree one after the other. The tree is stored here as the fixed
toppings of each node; the last model is the integer program itself.
"""

import gamspy as gp

NAMES = [
    "Buffalo mozzarella",
    "Gorgonzola",
    "Ricotta",
    "Burrata",
    "Parma ham",
    "Pancetta",
    "Salame",
    "Nduja",
    "Zucchini",
    "Fried aubergine",
    "Cherry tomatoes",
    "Bell peppers",
]
COST = [2, 1.5, 1, 3, 3, 2, 2, 0.5, 1, 2, 0.5, 1.5]
SCORE = [5, 3.1, 4.2, 4.7, 7.2, 4.2, 8.3, 4.8, 3.5, 5.2, 3.7, 4.1]
BUDGET = 7
# Fixed variables of each node of the tree.
TREE = {
    "root": {},
    "node_1": {10: 0},
    "node_2": {10: 1},
    "node_3": {10: 0, 1: 0},
    "node_4": {10: 0, 1: 1},
    "node_5": {10: 0, 1: 0, 5: 0},
    "node_6": {10: 0, 1: 0, 5: 1},
}


def solve():
    m = gp.Container()
    t = gp.Set(m, "t", records=[str(k) for k in range(1, 13)], description="toppings")
    cost = gp.Parameter(m, "cost", domain=t, records=[(str(k), v) for k, v in enumerate(COST, 1)])
    score = gp.Parameter(m, "score", domain=t, records=[(str(k), v) for k, v in enumerate(SCORE, 1)])
    x = gp.Variable(m, "x", type="binary", domain=t, description="topping is used")

    budget = gp.Equation(m, "budget")
    budget[...] = gp.Sum(t, cost[t] * x[t]) <= BUDGET

    total = gp.Sum(t, score[t] * x[t])
    relaxation = gp.Model(m, "relaxation", equations=[budget], problem="RMIP", sense="max", objective=total)
    nodes = {}
    for name, fixed in TREE.items():
        x.lo[t] = 0
        x.up[t] = 1
        for topping, value in fixed.items():
            x.fx[str(topping)] = value
        relaxation.solve()
        assert relaxation.status == gp.ModelStatus.OptimalGlobal
        nodes[name] = relaxation.objective_value

    x.lo[t] = 0
    x.up[t] = 1
    model = gp.Model(m, "toppings", equations=[budget], problem="MIP", sense="max", objective=total)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    chosen = [NAMES[int(k) - 1] for k, level in x.toDict().items() if level > 0.5]

    # Extension proposed in the book: at most one meat topping.
    meat = gp.Set(m, "meat", domain=t, records=["5", "6", "7", "8"])
    one_meat = gp.Equation(m, "one_meat")
    one_meat[...] = gp.Sum(meat[t], x[t]) <= 1
    extended = gp.Model(m, "extended", equations=[budget, one_meat], problem="MIP", sense="max", objective=total)
    extended.solve(options=gp.Options(relative_optimality_gap=0))
    assert extended.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "toppings": chosen, "one_meat": extended.objective_value, **nodes}


if __name__ == "__main__":
    print(solve())
