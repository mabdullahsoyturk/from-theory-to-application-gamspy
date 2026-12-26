"""Paths of five robots on a grid without collisions (Miscellaneous/Path Planning/path_planning.py).

Time-expanded network on a 10 x 5 grid with 20 time steps. Two robots may not share a node or an edge at the same
time, and nobody crosses the start or the destination of another robot. Start and destination nodes were drawn with
seed 2 by the original script.

The script ties moves to positions with two big-M type rows per move. Here a robot is at a node exactly if one of its
moves ends there, which has the same integer solutions and a much tighter relaxation.
"""

import gamspy as gp

COLUMNS, ROWS, STEPS = 10, 5, 20
WIDTH, HEIGHT = 50 / (COLUMNS - 1), 30 / (ROWS - 1)  # distance between neighboring nodes
ROBOTS = {0: [3, 6], 1: [7, 26], 2: [13, 47], 3: [23, 20], 4: [45, 17]}  # start, destination


def solve():
    m = gp.Container()
    nodes = [f"n{k}" for k in range(ROWS * COLUMNS)]
    t = gp.Set(m, "t", records=[f"t{k}" for k in range(STEPS)], description="time steps")
    n = gp.Set(m, "n", records=nodes, description="nodes of the grid")
    o = gp.Alias(m, "o", n)
    r = gp.Set(m, "r", records=[f"r{k}" for k in ROBOTS], description="robots")
    q = gp.Alias(m, "q", r)
    moves = {}
    for a in range(ROWS * COLUMNS):
        moves[a, a] = 0
        if a % COLUMNS < COLUMNS - 1:
            moves[a, a + 1] = moves[a + 1, a] = WIDTH
        if a + COLUMNS < ROWS * COLUMNS:
            moves[a, a + COLUMNS] = moves[a + COLUMNS, a] = HEIGHT
    move = gp.Set(
        m, "move", domain=[n, n], records=[(f"n{a}", f"n{b}") for a, b in moves], description="moves and waiting"
    )
    length = gp.Parameter(m, "length", domain=[n, n], records=[(f"n{a}", f"n{b}", d) for (a, b), d in moves.items()])
    ends = gp.Set(
        m, "ends", domain=[r, n], records=[(f"r{k}", f"n{node}") for k, pair in ROBOTS.items() for node in pair]
    )

    z = gp.Variable(m, "z", type="binary", domain=[r, n, t], description="robot r is at node n at time t")
    w = gp.Variable(m, "w", type="binary", domain=[r, n, n, t], description="robot r moves from n to o after time t")
    for k, (start, destination) in ROBOTS.items():
        z.fx[f"r{k}", f"n{start}", "t0"] = 1
        z.fx[f"r{k}", f"n{destination}", f"t{STEPS - 1}"] = 1
    last = gp.Ord(t) == gp.Card(t)

    position = gp.Equation(m, "position", domain=[r, t])
    position[r, t] = gp.Sum(n, z[r, n, t]) == 1
    capacity = gp.Equation(m, "capacity", domain=[n, t])
    capacity[n, t] = gp.Sum(r, z[r, n, t]) <= 1
    leave = gp.Equation(m, "leave", domain=[r, n, t])
    leave[r, n, t].where[~last] = z[r, n, t] == gp.Sum(move[n, o], w[r, n, o, t])
    arrive = gp.Equation(m, "arrive", domain=[r, n, t])
    arrive[r, o, t].where[~last] = z[r, o, t.lead(1)] == gp.Sum(move[n, o], w[r, n, o, t])
    single = gp.Equation(m, "single", domain=[n, o, t])
    single[move[n, o], t].where[~last] = gp.Sum(r, w[r, n, o, t]) <= 1
    swap = gp.Equation(m, "swap", domain=[n, o, t])
    swap[move[n, o], t].where[~last & (gp.Ord(n) < gp.Ord(o))] = gp.Sum(r, w[r, n, o, t] + w[r, o, n, t]) <= 1
    forbidden = gp.Equation(m, "forbidden", domain=[r, q, n])
    forbidden[r, q, n].where[ends[q, n] & ~gp.math.same_as(r, q)] = gp.Sum(t, z[r, n, t]) == 0

    model = gp.Model(
        m,
        "robots",
        equations=m.getEquations(),
        problem="MIP",
        sense="min",
        objective=gp.Sum([r, move[n, o], t], length[n, o] * w[r, n, o, t].where[~last]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0, threads=4))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
