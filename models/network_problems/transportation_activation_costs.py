"""Transportation with activation costs (TP variant with activation costs/main.ipynb).

The notebook adds the activation cost to the cost per unit and leaves the binary variables out of the objective;
"objective" reproduces that. "fixed_charge" pays the activation cost once per route in use. The notebook draws both
cost tables without a seed; one instance is stored in data/activation_costs.json.
"""

import json
from pathlib import Path

import gamspy as gp

DATA = json.loads((Path(__file__).parents[2] / "data" / "activation_costs.json").read_text())
SUPPLY = {"1": (10, 50), "2": (10, 80), "3": (10, 60)}
DEMAND = {"1": (50, 50), "2": (10, 40), "3": (70, 70), "4": (10, 50)}


def solve():
    m = gp.Container()
    d = gp.Set(m, "d", records=list(DEMAND), description="destinations")
    s = gp.Set(m, "s", records=list(SUPPLY), description="sources")
    route = gp.Set(m, "route", domain=[s, d], records=[row[:2] for row in DATA["unit_cost"]])
    unit = gp.Parameter(m, "unit", domain=[s, d], records=DATA["unit_cost"])
    activation = gp.Parameter(m, "activation", domain=[s, d], records=DATA["activation_cost"])
    supply_min = gp.Parameter(m, "supply_min", domain=s, records=[(k, v[0]) for k, v in SUPPLY.items()])
    supply_max = gp.Parameter(m, "supply_max", domain=s, records=[(k, v[1]) for k, v in SUPPLY.items()])
    demand_min = gp.Parameter(m, "demand_min", domain=d, records=[(k, v[0]) for k, v in DEMAND.items()])
    demand_max = gp.Parameter(m, "demand_max", domain=d, records=[(k, v[1]) for k, v in DEMAND.items()])
    big_m = max(high for _, high in SUPPLY.values())

    x = gp.Variable(m, "x", type="positive", domain=[s, d], description="amount shipped")
    y = gp.Variable(m, "y", type="binary", domain=[s, d], description="route is active")
    ship_min = gp.Equation(m, "ship_min", domain=s)
    ship_min[s] = gp.Sum(route[s, d], x[s, d]) >= supply_min[s]
    ship_max = gp.Equation(m, "ship_max", domain=s)
    ship_max[s] = gp.Sum(route[s, d], x[s, d]) <= supply_max[s]
    receive_min = gp.Equation(m, "receive_min", domain=d)
    receive_min[d] = gp.Sum(route[s, d], x[s, d]) >= demand_min[d]
    receive_max = gp.Equation(m, "receive_max", domain=d)
    receive_max[d] = gp.Sum(route[s, d], x[s, d]) <= demand_max[d]
    active = gp.Equation(m, "active", domain=[s, d])
    active[route] = x[route] <= big_m * y[route]

    objectives = {
        "per_unit": gp.Sum(route, (unit[route] + activation[route]) * x[route]),
        "fixed_charge": gp.Sum(route, unit[route] * x[route] + activation[route] * y[route]),
    }
    values = {}
    for name, objective in objectives.items():
        model = gp.Model(m, name, equations=m.getEquations(), problem="MIP", sense="min", objective=objective)
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values[name] = model.objective_value
    return {"objective": values["per_unit"], "fixed_charge": values["fixed_charge"]}


if __name__ == "__main__":
    print(solve())
