"""p-median problem for p = 1 to 10 (p-median/main.ipynb).

Example 9.4 of the book: 100 customers and 10 candidate facilities on a square, drawn with seed 42.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "p_median.json").read_text())


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(DATA["customers"]), description="customers")
    f = gp.Set(m, "f", records=list(DATA["facilities"]), description="facilities")
    axis = gp.Set(m, "axis", records=["x", "y"])
    place_i = gp.Parameter(m, "place_i", domain=[i, axis], records=_places(DATA["customers"]))
    place_f = gp.Parameter(m, "place_f", domain=[f, axis], records=_places(DATA["facilities"]))
    distance = gp.Parameter(m, "distance", domain=[i, f])
    distance[i, f] = gp.math.sqrt(gp.Sum(axis, gp.math.sqr(place_i[i, axis] - place_f[f, axis])))
    p = gp.Parameter(m, "p", description="number of facilities that may be opened")

    y = gp.Variable(m, "y", type="binary", domain=f, description="facility is open")
    x = gp.Variable(m, "x", type="binary", domain=[i, f], description="customer i is served by facility f")
    served = gp.Equation(m, "served", domain=i)
    served[i] = gp.Sum(f, x[i, f]) == 1
    number = gp.Equation(m, "number")
    number[...] = gp.Sum(f, y[f]) <= p
    activation = gp.Equation(m, "activation", domain=f)
    activation[f] = gp.Sum(i, x[i, f]) <= gp.Card(i) * y[f]

    model = gp.Model(
        m,
        "p_median",
        equations=[served, number, activation],
        problem="MIP",
        sense="min",
        objective=gp.Sum([i, f], distance[i, f] * x[i, f]),
    )
    values = []
    for count in range(1, 11):
        p[...] = count
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values.append(model.objective_value)
    return {"objective": values[-1], "distances": values, "distances_rounded": [round(v, 1) for v in values]}


def _places(table):
    return [(name, axis, place[axis]) for name, place in table.items() for axis in ("x", "y")]


if __name__ == "__main__":
    print(solve())
