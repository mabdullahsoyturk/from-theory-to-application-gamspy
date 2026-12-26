"""Maximum flow by arcs and by paths (Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb).

Example 12.1 of the book. Section 12.3 describes the path formulation on the same network, solved by column
generation: a path has a positive reduced profit if its length in terms of the arc duals is below one.
"""

import gamspy as gp

CAPACITY = {("S", "B"): 4, ("S", "C"): 5, ("B", "C"): 3, ("B", "D"): 1, ("C", "D"): 6, ("C", "T"): 5, ("D", "T"): 2}


def solve():
    m = gp.Container()
    v = gp.Set(m, "v", records=["S", "B", "C", "D", "T"], description="vertices")
    w = gp.Alias(m, "w", v)
    arc = gp.Set(m, "arc", domain=[v, v], records=list(CAPACITY))
    capacity = gp.Parameter(m, "capacity", domain=[v, v], records=[(*key, u) for key, u in CAPACITY.items()])
    source = gp.Set(m, "source", domain=v, records=["S"])
    sink = gp.Set(m, "sink", domain=v, records=["T"])

    # Arc formulation of the notebook.
    f = gp.Variable(m, "f", type="positive", domain=[v, v], description="flow on an arc")
    f.up[arc] = capacity[arc]
    balance = gp.Equation(m, "balance", domain=v)
    balance[v].where[~source[v] & ~sink[v]] = gp.Sum(arc[v, w], f[v, w]) == gp.Sum(arc[w, v], f[w, v])
    arcs = gp.Model(
        m,
        "arcs",
        equations=[balance],
        problem="LP",
        sense="max",
        objective=gp.Sum(arc["S", w], f["S", w]) - gp.Sum(arc[w, "S"], f[w, "S"]),
    )
    arcs.solve()
    assert arcs.status == gp.ModelStatus.OptimalGlobal

    # Path formulation: the master problem starts without paths, the pricing problem is a shortest path.
    p = gp.Set(m, "p", records=[f"p{k}" for k in range(1, 21)], description="paths")
    uses = gp.Set(m, "uses", domain=[p, v, v], description="path p uses the arc")
    known = gp.Set(m, "known", domain=p, description="generated paths")
    h = gp.Variable(m, "h", type="positive", domain=p, description="flow on a path")
    limit = gp.Equation(m, "limit", domain=[v, w])
    limit[arc[v, w]] = gp.Sum(known[p].where[uses[p, v, w]], h[p]) <= capacity[v, w]
    master = gp.Model(m, "master", equations=[limit], problem="LP", sense="max", objective=gp.Sum(known[p], h[p]))

    length = gp.Parameter(m, "length", domain=[v, v], description="dual value of the arc capacity")
    x = gp.Variable(m, "x", type="positive", domain=[v, v], description="arc is on the new path")
    unit = gp.Equation(m, "unit", domain=v)
    unit[v] = (
        gp.Sum(arc[v, w], x[v, w]) - gp.Sum(arc[w, v], x[w, v])
        == gp.Number(1).where[source[v]] - gp.Number(1).where[sink[v]]
    )
    pricing = gp.Model(
        m, "pricing", equations=[unit], problem="LP", sense="min", objective=gp.Sum(arc, length[arc] * x[arc])
    )

    flow = 0
    for name in p.toList():
        pricing.solve()
        assert pricing.status == gp.ModelStatus.OptimalGlobal
        if pricing.objective_value > 1 - 1e-6:
            break
        known[name] = True
        uses[name, v, w].where[arc[v, w]] = x.l[v, w] > 0.5
        master.solve()
        assert master.status == gp.ModelStatus.OptimalGlobal
        flow = master.objective_value
        length[arc] = limit.m[arc]
    return {"objective": arcs.objective_value, "path_formulation": flow}


if __name__ == "__main__":
    print(solve())
