"""Uncapacitated facility location for two distance costs (facility location/main.ipynb).

Example 9.5 of the book: 100 customers and 10 facilities with fixed costs, drawn with seed 42.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "facility_location.json").read_text())


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(DATA["customers"]), description="customers")
    f = gp.Set(m, "f", records=list(DATA["facilities"]), description="facilities")
    axis = gp.Set(m, "axis", records=["x", "y"])
    place_i = gp.Parameter(m, "place_i", domain=[i, axis], records=_places(DATA["customers"]))
    place_f = gp.Parameter(m, "place_f", domain=[f, axis], records=_places(DATA["facilities"]))
    fixed = gp.Parameter(m, "fixed", domain=f, records=[(name, v["C"]) for name, v in DATA["facilities"].items()])
    unit = gp.Parameter(m, "unit", description="cost per unit of distance")
    distance = gp.Parameter(m, "distance", domain=[i, f])
    distance[i, f] = gp.math.sqrt(gp.Sum(axis, gp.math.sqr(place_i[i, axis] - place_f[f, axis])))

    y = gp.Variable(m, "y", type="binary", domain=f, description="facility is open")
    x = gp.Variable(m, "x", type="binary", domain=[i, f], description="customer i is served by facility f")
    served = gp.Equation(m, "served", domain=i)
    served[i] = gp.Sum(f, x[i, f]) == 1
    activation = gp.Equation(m, "activation", domain=f)
    activation[f] = gp.Sum(i, x[i, f]) <= gp.Card(i) * y[f]

    model = gp.Model(
        m,
        "facilities",
        equations=[served, activation],
        problem="MIP",
        sense="min",
        objective=gp.Sum([i, f], unit * distance[i, f] * x[i, f]) + gp.Sum(f, fixed[f] * y[f]),
    )
    result = {}
    for cost in (200, 500):
        unit[...] = cost
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        result[f"cost_{cost}"] = model.objective_value
        result[f"open_{cost}"] = [int(name) for name, level in y.toDict().items() if level > 0.5]
    return {"objective": result["cost_200"], "cost_200_rounded": round(result["cost_200"], 1), **result}


def _places(table):
    return [(name, axis, place[axis]) for name, place in table.items() for axis in ("x", "y")]


if __name__ == "__main__":
    print(solve())
