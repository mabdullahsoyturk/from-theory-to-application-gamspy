"""Minimum spanning tree over six states (Minimum Spanning Tree (MST) Problem/main.ipynb).

Example 12.7 of the book, solved with all subtour constraints and, as the book suggests as an alternative, with
constraints added only for the cycles that appear in the solution.
"""

from itertools import combinations

import gamspy as gp

DISTANCE = {
    ("TX", "AK"): 446,
    ("TX", "LA"): 432,
    ("AK", "LA"): 343,
    ("AK", "TN"): 347,
    ("AK", "AL"): 463,
    ("LA", "TN"): 587,
    ("LA", "AL"): 365,
    ("TN", "NC"): 539,
    ("AL", "TN"): 281,
    ("AL", "NC"): 569,
}
STATES = ["TX", "AK", "LA", "TN", "AL", "NC"]


def spanning_tree(subsets, on_demand):
    m = gp.Container()
    v = gp.Set(m, "v", records=STATES, description="states")
    w = gp.Alias(m, "w", v)
    edge = gp.Set(m, "edge", domain=[v, v], records=list(DISTANCE))
    distance = gp.Parameter(m, "distance", domain=[v, v], records=[(*key, km) for key, km in DISTANCE.items()])
    s = gp.Set(m, "s", records=[f"s{k}" for k in range(100)], description="subsets of states")
    member = gp.Set(m, "member", domain=[s, v])
    active = gp.Set(m, "active", domain=s)
    x = gp.Variable(m, "x", type="binary", domain=[v, v], description="edge is in the tree")

    number = gp.Equation(m, "number")
    number[...] = gp.Sum(edge, x[edge]) == gp.Card(v) - 1
    no_cycle = gp.Equation(m, "no_cycle", domain=s)
    no_cycle[active[s]] = gp.Sum(edge[v, w].where[member[s, v] & member[s, w]], x[v, w]) <= gp.Sum(member[s, v], 1) - 1
    full = gp.Model(
        m,
        "tree",
        equations=[number, no_cycle],
        problem="MIP",
        sense="min",
        objective=gp.Sum(edge, distance[edge] * x[edge]),
    )
    start = gp.Model(
        m, "start", equations=[number], problem="MIP", sense="min", objective=gp.Sum(edge, distance[edge] * x[edge])
    )

    def add(vertices):
        name = f"s{len(active)}"
        active[name] = True
        for vertex in vertices:
            member[name, vertex] = True

    for subset in subsets:
        add(subset)
    model = full if subsets else start
    while True:
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        groups = cyclic_components([key for key, level in x.toDict().items() if level > 0.5])
        if not on_demand or not groups:
            return model.objective_value, len(active)
        for group in groups:
            add(group)
        model = full


def cyclic_components(edges):
    """Connected components that contain at least as many edges as vertices."""
    groups = {name: {name} for name in STATES}
    for a, b in edges:
        merged = groups[a] | groups[b]
        for name in merged:
            groups[name] = merged
    unique = {frozenset(group) for group in groups.values()}
    return [sorted(group) for group in unique if sum(a in group for a, _ in edges) >= len(group)]


def solve():
    subsets = [subset for size in (3, 4, 5) for subset in combinations(STATES, size)]
    complete, _ = spanning_tree(subsets, on_demand=False)
    generated, cuts = spanning_tree([], on_demand=True)
    return {"objective": complete, "generated_constraints": generated, "cuts": cuts}


if __name__ == "__main__":
    print(solve())
