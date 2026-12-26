"""Branch and bound on the truck fleet with higher prices (Section 7.3 of the book).

Best-bound search written in Python; GAMSPy solves the relaxation of every node. The node values are returned in the
order in which the nodes are solved.
"""

import math

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["x1", "x2"], description="truck types")
    customers = gp.Parameter(m, "customers", domain=i, records=[("x1", 2), ("x2", 5)])
    price = gp.Parameter(m, "price", domain=i, records=[("x1", 3.5), ("x2", 4.5)])
    x = gp.Variable(m, "x", type="positive", domain=i, description="trucks purchased")
    budget = gp.Equation(m, "budget")
    budget[...] = gp.Sum(i, price[i] * x[i]) <= 36
    relaxation = gp.Model(
        m, "relaxation", equations=[budget], problem="LP", sense="max", objective=gp.Sum(i, customers[i] * x[i])
    )

    def relax(bounds):
        """Return (value, point) of the relaxation, or None if the node is infeasible."""
        if any(low > high for low, high in bounds.values()):
            return None
        for name, (low, high) in bounds.items():
            x.lo[name] = low
            x.up[name] = high
        relaxation.solve()
        if relaxation.status in (gp.ModelStatus.InfeasibleGlobal, gp.ModelStatus.InfeasibleNoSolution):
            return None
        assert relaxation.status == gp.ModelStatus.OptimalGlobal
        return relaxation.objective_value, x.toDict()

    root = {"x1": (0, 8), "x2": (0, 6)}
    nodes = [(relax(root), root)]
    explored = [nodes[0][0][0]]
    best, incumbent = -math.inf, None
    while nodes:
        nodes.sort(key=lambda node: node[0][0])
        (value, point), bounds = nodes.pop()
        if value <= best + 1e-9:
            continue
        fractional = [name for name, level in point.items() if abs(level - round(level)) > 1e-6]
        if not fractional:
            best, incumbent = value, {name: round(level) for name, level in point.items()}
            continue
        name = fractional[0]
        low, high = bounds[name]
        for branch in ((low, math.floor(point[name])), (math.ceil(point[name]), high)):
            child = {**bounds, name: branch}
            result = relax(child)
            explored.append(result[0] if result else None)
            if result and result[0] > best + 1e-9:
                nodes.append((result, child))
    return {"objective": best, "trucks": list(incumbent.values()), "root": explored[0], "nodes": explored}


if __name__ == "__main__":
    print(solve())
