"""Flow problem on a directed graph, shared by the network models."""

import gamspy as gp


def minimum_cost_flow(arcs, supply, binary=False):
    """Minimum cost flow; arcs maps (from, to) to (cost, capacity) with capacity None for unlimited arcs."""
    m = gp.Container()
    v = gp.Set(m, "v", records=list(supply), description="vertices")
    w = gp.Alias(m, "w", v)
    arc = gp.Set(m, "arc", domain=[v, v], records=list(arcs))
    cost = gp.Parameter(m, "cost", domain=[v, v], records=[(*key, value[0]) for key, value in arcs.items()])
    net = gp.Parameter(m, "net", domain=v, records=list(supply.items()), description="outflow minus inflow")
    x = gp.Variable(m, "x", type="binary" if binary else "positive", domain=[v, v], description="flow")
    for key, (_, capacity) in arcs.items():
        if capacity is not None:
            x.up[key] = capacity

    balance = gp.Equation(m, "balance", domain=v)
    balance[v] = gp.Sum(arc[v, w], x[v, w]) - gp.Sum(arc[w, v], x[w, v]) == net[v]

    model = gp.Model(
        m,
        "flow",
        equations=[balance],
        problem="MIP" if binary else "LP",
        sense="min",
        objective=gp.Sum(arc[v, w], cost[v, w] * x[v, w]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0) if binary else None)
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, {key: level for key, level in x.toDict().items() if level > 1e-6}


def path(flow, source):
    """Vertices of a path from the source, given the arcs with positive flow."""
    follow = {a: b for a, b in flow}
    vertices = [source]
    while vertices[-1] in follow:
        vertices.append(follow[vertices[-1]])
    return vertices
