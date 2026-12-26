"""Coloring the map of the United States (Graph Coloring/main.py).

Example 12.5 of the book; one potential color per state, used in consecutive order. data/adjacent_states.json holds
the public-domain adjacency list by Gregg Lind that comes with the script.
"""

import json
from pathlib import Path

import gamspy as gp

NEIGHBORS = json.loads((Path(__file__).parents[2] / "data" / "adjacent_states.json").read_text())


def solve():
    m = gp.Container()
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(len(NEIGHBORS))], description="colors")
    v = gp.Set(m, "v", records=list(NEIGHBORS), description="states")
    w = gp.Alias(m, "w", v)
    order = {state: k for k, state in enumerate(NEIGHBORS)}
    edges = [(a, b) for a, others in NEIGHBORS.items() for b in others if order[a] < order[b]]
    edge = gp.Set(m, "edge", domain=[v, v], records=edges)
    x = gp.Variable(m, "x", type="binary", domain=[v, c], description="state v gets color c")
    y = gp.Variable(m, "y", type="binary", domain=c, description="color is used")

    one = gp.Equation(m, "one", domain=v)
    one[v] = gp.Sum(c, x[v, c]) == 1
    active = gp.Equation(m, "active", domain=[v, c])
    active[v, c] = x[v, c] <= y[c]
    differ = gp.Equation(m, "differ", domain=[v, w, c])
    differ[edge[v, w], c] = x[v, c] + x[w, c] <= 1
    consecutive = gp.Equation(m, "consecutive", domain=c)
    consecutive[c].where[gp.Ord(c) > 1] = y[c] <= y[c.lag(1)]

    model = gp.Model(m, "coloring", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(c, y[c]))
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value, "edges": len(edges)}


if __name__ == "__main__":
    print(solve())
