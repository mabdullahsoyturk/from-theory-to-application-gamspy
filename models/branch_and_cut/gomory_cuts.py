"""Gomory fractional cuts for a two-variable integer program (Section 8.2.1 of the book).

max 8 x1 + 5 x2 with x1 + x2 <= 6 and 9 x1 + 5 x2 <= 45. The relaxation is solved with GAMSPy, a cut is read from the
simplex tableau of its optimal basis, expressed in x1 and x2 and added to the model, until the solution is integer.
"""

import gamspy as gp
import numpy as np

COST = [8, 5]
ROWS = [([1, 1], 6), ([9, 5], 45)]


def fractional_cut(rows, x):
    """Gomory cut (coefficients, right-hand side) for the first fractional basic variable at the vertex x."""
    a = np.array([row for row, _ in rows], dtype=float)
    b = np.array([rhs for _, rhs in rows], dtype=float)
    count = len(rows)
    tableau = np.hstack([a, np.eye(count)])  # integer data, so the slack variables are integer as well
    values = np.concatenate([x, b - a @ x])
    basis = np.argsort(-values, kind="stable")[:count]
    body = np.linalg.solve(tableau[:, basis], np.column_stack([tableau, b]))
    row = next(
        body[k] for k, column in sorted(enumerate(basis), key=lambda e: e[1]) if abs(values[column] % 1 - 0.5) < 0.499
    )
    fractions = np.round(row, 9) % 1  # sum(fraction * variable) >= fraction of the right-hand side
    # Replace the slack variables s = b - a x and write the cut as coefficients * x <= right-hand side.
    slack = fractions[2 : 2 + count]
    coefficients = slack @ a - fractions[:2]
    rhs = slack @ b - fractions[-1]
    scale = min(abs(c) for c in coefficients if abs(c) > 1e-9)
    for factor in range(1, 100):
        scaled = np.append(coefficients, rhs) / scale * factor
        if np.allclose(scaled, np.round(scaled), atol=1e-6):
            return [int(round(c)) for c in scaled[:2]], int(round(scaled[2]))
    raise ValueError("no integer form of the cut found")


def solve():
    m = gp.Container()
    j = gp.Set(m, "j", records=["x1", "x2"])
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, 21)], description="rows, original and cuts")
    used = gp.Set(m, "used", domain=r)
    a = gp.Parameter(m, "a", domain=[r, j])
    b = gp.Parameter(m, "b", domain=r)
    c = gp.Parameter(m, "c", domain=j, records=list(zip(["x1", "x2"], COST)))
    x = gp.Variable(m, "x", type="positive", domain=j)
    row = gp.Equation(m, "row", domain=r)
    row[r].where[used[r]] = gp.Sum(j, a[r, j] * x[j]) <= b[r]
    model = gp.Model(m, "relaxation", equations=[row], problem="LP", sense="max", objective=gp.Sum(j, c[j] * x[j]))

    rows, cuts, bounds = [], [], []
    pending = list(ROWS)
    while True:
        for coefficients, rhs in pending:
            rows.append((coefficients, rhs))
            label = f"r{len(rows)}"
            used[label] = True
            a[label, "x1"], a[label, "x2"], b[label] = *coefficients, rhs
        model.solve()
        assert model.status == gp.ModelStatus.OptimalGlobal
        point = np.array([x.toDict()[name] for name in ("x1", "x2")])
        bounds.append(model.objective_value)
        if np.allclose(point, np.round(point), atol=1e-6):
            break
        cut = fractional_cut(rows, point)
        cuts.append(cut)
        pending = [cut]
    return {"objective": bounds[-1], "point": point.tolist(), "relaxation": bounds[0], "first_cut": list(cuts[0])}


if __name__ == "__main__":
    print(solve())
