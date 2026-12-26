"""The two-variable integer programs that motivate cutting planes, with their relaxations (Chapter 8 of the book)."""

import gamspy as gp

# name: (objective, [(coefficients, right-hand side of <=)])
PROGRAMS = {
    "extra_corner": ((1, 1), [((1, 0), 2), ((1, 2), 4), ((-1, 2), 2)]),  # (8.1)-(8.5)
    "fractional_bounds": ((1, 1), [((1, 0), 5 / 2), ((0, 1), 7 / 2)]),
    "triangle": ((0, 1), [((3, 2), 6), ((-3, 2), 0)]),
}


def solve_program(cost, rows):
    m = gp.Container()
    j = gp.Set(m, "j", records=["x1", "x2"])
    r = gp.Set(m, "r", records=[f"r{k}" for k in range(1, len(rows) + 1)])
    matrix = [(f"r{k}", f"x{n}", v) for k, row in enumerate(rows, 1) for n, v in enumerate(row[0], 1)]
    a = gp.Parameter(m, "a", domain=[r, j], records=matrix)
    b = gp.Parameter(m, "b", domain=r, records=[(f"r{k}", row[1]) for k, row in enumerate(rows, 1)])
    c = gp.Parameter(m, "c", domain=j, records=list(zip(["x1", "x2"], cost)))
    x = gp.Variable(m, "x", type="integer", domain=j)
    row = gp.Equation(m, "row", domain=r)
    row[r] = gp.Sum(j, a[r, j] * x[j]) <= b[r]
    values = {}
    for problem in ("RMIP", "MIP"):
        model = gp.Model(
            m, problem.lower(), equations=[row], problem=problem, sense="max", objective=gp.Sum(j, c[j] * x[j])
        )
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values[problem] = model.objective_value
    return {"relaxation": values["RMIP"], "integer": values["MIP"]}


def solve():
    return {name: solve_program(*program) for name, program in PROGRAMS.items()}


if __name__ == "__main__":
    print(solve())
