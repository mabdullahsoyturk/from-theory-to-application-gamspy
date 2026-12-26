"""The knight on the way to the castle, a shortest path (Shortest Path with PuLP/SP_notebook.ipynb).

The notebook uses PuLP and the script Gurobi for the same model. data/knight_network.json holds Knight_network.xlsx.
"""

import json
from pathlib import Path

import gamspy as gp

ARCS = json.loads((Path(__file__).parents[2] / "data" / "knight_network.json").read_text())


def solve():
    m = gp.Container()
    n = gp.Set(m, "n", records=sorted({node for row in ARCS for node in row[:2]}), description="places")
    k = gp.Alias(m, "k", n)
    arc = gp.Set(m, "arc", domain=[n, n], records=[row[:2] for row in ARCS])
    cost = gp.Parameter(m, "cost", domain=[n, n], records=[(a, b, energy) for a, b, _, energy in ARCS])
    net = gp.Parameter(m, "net", domain=n, records=[("A", 1), ("M", -1)], description="start and castle")
    x = gp.Variable(m, "x", type="binary", domain=[n, n], description="arc is on the path")
    balance = gp.Equation(m, "balance", domain=n)
    balance[n] = gp.Sum(arc[n, k], x[n, k]) - gp.Sum(arc[k, n], x[k, n]) == net[n]
    model = gp.Model(
        m, "knight", equations=[balance], problem="MIP", sense="min", objective=gp.Sum(arc, cost[arc] * x[arc])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
