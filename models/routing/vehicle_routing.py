"""Capacitated vehicle routing with two vehicles (Example 13.2 of the book).

The customers and distances of Example 13.1, a demand of 20 each and a vehicle capacity of 40. The depot appears as
start node 0 and end node 5.
"""

import gamspy as gp

NODES = ["0", "1", "2", "3", "4", "5"]
CUSTOMERS = NODES[1:5]
DEPOT = {"1": 26, "2": 33, "3": 21, "4": 14}
BETWEEN = {("1", "2"): 36, ("1", "3"): 45, ("1", "4"): 28, ("2", "3"): 50, ("2", "4"): 46, ("3", "4"): 20}
DEMAND, CAPACITY, VEHICLES = 20, 40, ["v1", "v2"]


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=NODES, description="start depot, customers, end depot")
    j = gp.Alias(m, "j", i)
    k = gp.Set(m, "k", records=VEHICLES, description="vehicles")
    n = gp.Set(m, "n", domain=i, records=CUSTOMERS, description="customers")
    lengths = {("0", c): km for c, km in DEPOT.items()}
    lengths.update({(c, "5"): km for c, km in DEPOT.items()})
    lengths.update({key: km for (a, b), km in BETWEEN.items() for key in ((a, b), (b, a))})
    arc = gp.Set(m, "arc", domain=[i, i], records=list(lengths))
    distance = gp.Parameter(m, "distance", domain=[i, i], records=[(*key, km) for key, km in lengths.items()])
    x = gp.Variable(m, "x", type="binary", domain=[i, i, k], description="vehicle k drives from i to j")
    q = gp.Variable(m, "q", type="positive", domain=[i, k], description="load collected up to node i")
    q.up[i, k] = CAPACITY

    visit = gp.Equation(m, "visit", domain=i)
    visit[n[i]] = gp.Sum([arc[i, j], k], x[i, j, k]) == 1
    flow = gp.Equation(m, "flow", domain=[i, k])
    flow[n[i], k] = gp.Sum(arc[i, j], x[i, j, k]) == gp.Sum(arc[j, i], x[j, i, k])
    start = gp.Equation(m, "start", domain=k)
    start[k] = gp.Sum(arc["0", j], x["0", j, k]) <= 1
    load = gp.Equation(m, "load", domain=[i, j, k])
    load[arc[i, j], k] = q[j, k] >= q[i, k] + DEMAND * gp.Number(1).where[n[j]] - (CAPACITY + DEMAND) * (1 - x[i, j, k])

    model = gp.Model(
        m,
        "cvrp",
        equations=[visit, flow, start, load],
        problem="MIP",
        sense="min",
        objective=gp.Sum([arc[i, j], k], distance[i, j] * x[i, j, k]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
