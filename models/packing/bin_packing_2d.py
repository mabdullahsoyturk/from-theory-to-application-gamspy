"""Two-dimensional bin packing with rotation (2D Horizontal Bin Packing Problem (BPP)/main.ipynb).

Example 10.2 of the book: 16 boxes, two bins of each of two types. Some boxes only fit certain bin types, some may
not be rotated and some may not share a bin.
"""

import gamspy as gp

BINS = {"1": (10, 7, 10), "2": (10, 7, 10), "3": (8, 5, 8), "4": (8, 5, 8)}  # length, width, cost
LARGE, SMALL = ["1", "2"], ["3", "4"]
# length, width, allowed bins, may be rotated, incompatible boxes
BOXES = {
    1: (4, 2, LARGE + SMALL, True, [12, 15]),
    2: (2, 3, LARGE + SMALL, True, [12, 16]),
    3: (2, 5, LARGE, False, []),
    4: (5, 1, LARGE, True, [14]),
    5: (3, 3, LARGE + SMALL, True, []),
    6: (3, 2, LARGE + SMALL, True, []),
    7: (2, 3, LARGE + SMALL, True, [13]),
    8: (5, 2, LARGE + SMALL, True, [14]),
    9: (3, 1, LARGE, False, []),
    10: (2, 1, LARGE + SMALL, True, []),
    11: (5, 1, LARGE + SMALL, True, [15]),
    12: (4, 3, SMALL, False, [2]),
    13: (4, 2, LARGE + SMALL, True, [3]),
    14: (2, 1, LARGE + SMALL, True, [4]),
    15: (2, 3, LARGE + SMALL, True, [5]),
    16: (2, 6, LARGE + SMALL, True, [2, 3]),
}
EPSILON = 0.1


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=[str(k) for k in BOXES], description="boxes")
    j = gp.Alias(m, "j", i)
    b = gp.Set(m, "b", records=list(BINS), description="bins")
    side = gp.Set(m, "side", records=["length", "width"], description="sides of a box and of a bin")
    s = gp.Alias(m, "s", side)
    allowed = gp.Set(m, "allowed", domain=[i, b], records=[(str(k), n) for k, v in BOXES.items() for n in v[2]])
    clash = gp.Set(m, "clash", domain=[i, i], records=[(str(k), str(n)) for k, v in BOXES.items() for n in v[4]])
    together = gp.Set(m, "together", domain=[i, i, b], description="both boxes may go into bin b")
    together[i, j, b] = allowed[i, b] & allowed[j, b] & ~gp.math.same_as(i, j)
    fixed = gp.Set(m, "fixed", domain=i, records=[str(k) for k, v in BOXES.items() if not v[3]])
    twins = gp.Set(m, "twins", domain=[b, b], records=[("1", "2"), ("3", "4")], description="bins of the same type")
    a = gp.Alias(m, "a", b)

    size = gp.Parameter(
        m,
        "size",
        domain=[i, side],
        records=[(str(k), n, v[q]) for k, v in BOXES.items() for q, n in enumerate(side.toList())],
    )
    room = gp.Parameter(
        m,
        "room",
        domain=[b, side],
        records=[(k, n, v[q]) for k, v in BINS.items() for q, n in enumerate(side.toList())],
    )
    cost = gp.Parameter(m, "cost", domain=b, records=[(k, v[2]) for k, v in BINS.items()])
    longest = gp.Parameter(m, "longest", domain=side)
    longest[side] = gp.Smax(b, room[b, side])

    place = gp.Variable(m, "place", type="positive", domain=[i, side], description="lower left corner")
    r = gp.Variable(m, "r", type="binary", domain=[i, side, side], description="side of the bin parallel to a box side")
    p = gp.Variable(m, "p", type="binary", domain=[i, b], description="box i is in bin b")
    ahead = gp.Variable(m, "ahead", type="binary", domain=[i, i, side], description="i is left of or below j")
    z = gp.Variable(m, "z", type="binary", domain=b, description="bin is used")

    extent = place[i, side] + gp.Sum(s, size[i, s] * r[i, side, s])
    apart = gp.Equation(m, "apart", domain=[i, j, b])
    apart[together[i, j, b]] = gp.Sum(side, ahead[i, j, side] + ahead[j, i, side]) >= p[i, b] + p[j, b] - 1
    pairs = gp.Sum(b.where[together[i, j, b]], 1)
    after = gp.Equation(m, "after", domain=[i, j, side])
    after[i, j, side].where[pairs] = place[j, side] >= extent - longest[side] * (1 - ahead[i, j, side])
    overlap = gp.Equation(m, "overlap", domain=[i, j, side])
    overlap[i, j, side].where[pairs] = place[j, side] + EPSILON <= extent + longest[side] * ahead[i, j, side]
    inside = gp.Equation(m, "inside", domain=[i, side])
    inside[i, side] = extent <= gp.Sum(b.where[allowed[i, b]], room[b, side] * p[i, b])
    one_side = gp.Equation(m, "one_side", domain=[i, side])
    one_side[i, side] = gp.Sum(s, r[i, side, s]) == 1
    one_direction = gp.Equation(m, "one_direction", domain=[i, side])
    one_direction[i, side] = gp.Sum(s, r[i, s, side]) == 1
    r.fx[fixed[i], side, side] = 1
    packed = gp.Equation(m, "packed", domain=i)
    packed[i] = gp.Sum(b.where[allowed[i, b]], p[i, b]) == 1
    used = gp.Equation(m, "used", domain=[i, b])
    used[allowed[i, b]] = p[i, b] <= z[b]
    separate = gp.Equation(m, "separate", domain=[i, j, b])
    separate[together[i, j, b]].where[clash[i, j]] = p[i, b] + p[j, b] <= 1
    symmetry = gp.Equation(m, "symmetry", domain=[a, b])
    symmetry[twins[a, b]] = z[b] <= z[a]

    model = gp.Model(
        m, "packing", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(b, cost[b] * z[b])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
