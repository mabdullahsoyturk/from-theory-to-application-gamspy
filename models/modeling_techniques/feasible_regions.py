"""Points restricted to one of several boxes with big-M constraints (Examples 4.5 and 4.6 of the book).

One of the regions F1 and F2 must hold in the first example, one of F1, F2 and F3 in the second. The objectives
x1 + x2 and x1 + 4 x2 are the two of Example 4.5. Every bound of a box gets its own big M, the smallest valid value.
"""

import gamspy as gp

BOXES = {"F1": ((2, 4), (4, 6)), "F2": ((5, 8), (2, 3)), "F3": ((2.5, 4), (2.5, 3.5))}  # (x1 range, x2 range)


def optimum(boxes, active, cost):
    m = gp.Container()
    n = gp.Set(m, "n", records=list(boxes), description="regions")
    d = gp.Set(m, "d", records=["x1", "x2"], description="coordinates")
    table = {(name, axis): box[k] for name, box in boxes.items() for k, axis in enumerate(["x1", "x2"])}
    low = gp.Parameter(m, "low", domain=[n, d], records=[(*key, v[0]) for key, v in table.items()])
    high = gp.Parameter(m, "high", domain=[n, d], records=[(*key, v[1]) for key, v in table.items()])
    c = gp.Parameter(m, "c", domain=d, records=list(zip(["x1", "x2"], cost)))
    big_low = gp.Parameter(m, "big_low", domain=[n, d], description="big M of the lower bounds")
    big_high = gp.Parameter(m, "big_high", domain=[n, d], description="big M of the upper bounds")
    o = gp.Alias(m, "o", n)
    big_low[n, d] = low[n, d] - gp.Smin(o, low[o, d])
    big_high[n, d] = gp.Smax(o, high[o, d]) - high[n, d]

    x = gp.Variable(m, "x", type="positive", domain=d)
    y = gp.Variable(m, "y", type="binary", domain=n, description="1 if region n is enforced")
    above = gp.Equation(m, "above", domain=[n, d])
    above[n, d] = x[d] >= low[n, d] - big_low[n, d] * (1 - y[n])
    below = gp.Equation(m, "below", domain=[n, d])
    below[n, d] = x[d] <= high[n, d] + big_high[n, d] * (1 - y[n])
    count = gp.Equation(m, "count")
    count[...] = gp.Sum(n, y[n]) == active

    model = gp.Model(
        m, "regions", equations=m.getEquations(), problem="MIP", sense="min", objective=gp.Sum(d, c[d] * x[d])
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value, list(x.toDict().values())


def solve():
    two = {name: BOXES[name] for name in ("F1", "F2")}
    first, point_1 = optimum(two, 1, (1, 1))
    second, point_2 = optimum(two, 1, (1, 4))
    one_of_three, _ = optimum(BOXES, 1, (1, 1))
    return {
        "objective": first,
        "point": point_1,
        "objective_1_4": second,
        "point_1_4": point_2,
        "one_of_three": one_of_three,
    }


if __name__ == "__main__":
    print(solve())
