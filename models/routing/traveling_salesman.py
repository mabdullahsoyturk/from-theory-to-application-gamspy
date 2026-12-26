"""Traveling salesman problem with MTZ constraints (Example 13.1 of the book)."""

import gamspy as gp

NODES = ["d", "1", "2", "3", "4"]
DISTANCE = {
    ("1", "d"): 26,
    ("2", "d"): 33,
    ("3", "d"): 21,
    ("4", "d"): 14,
    ("1", "2"): 36,
    ("1", "3"): 45,
    ("1", "4"): 28,
    ("2", "3"): 50,
    ("2", "4"): 46,
    ("3", "4"): 20,
}


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=NODES, description="depot and customers")
    j = gp.Alias(m, "j", i)
    n = gp.Set(m, "n", domain=i, records=NODES[1:], description="customers")
    arc = gp.Set(m, "arc", domain=[i, i])
    arc[i, j] = ~gp.math.same_as(i, j)
    records = [(*key, km) for (a, b), km in DISTANCE.items() for key in ((a, b), (b, a))]
    distance = gp.Parameter(m, "distance", domain=[i, i], records=records)
    x = gp.Variable(m, "x", type="binary", domain=[i, i], description="j is visited directly after i")
    u = gp.Variable(m, "u", type="positive", domain=i, description="position in the tour")
    u.lo[n] = 1
    u.up[n] = gp.Card(n)

    leave = gp.Equation(m, "leave", domain=i)
    leave[i] = gp.Sum(arc[i, j], x[i, j]) == 1
    enter = gp.Equation(m, "enter", domain=j)
    enter[j] = gp.Sum(arc[i, j], x[i, j]) == 1
    order = gp.Equation(m, "order", domain=[i, j])
    order[arc[i, j]].where[n[i] & n[j]] = u[j] >= u[i] + 1 - gp.Card(n) * (1 - x[i, j])

    model = gp.Model(
        m,
        "tsp",
        equations=[leave, enter, order],
        problem="MIP",
        sense="min",
        objective=gp.Sum(arc, distance[arc] * x[arc]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    follow = {a: b for (a, b), level in x.toDict().items() if level > 0.5}
    tour = ["d"]
    while len(tour) == 1 or tour[-1] != "d":
        tour.append(follow[tour[-1]])
    return {"objective": model.objective_value, "tour": tour}


if __name__ == "__main__":
    print(solve())
