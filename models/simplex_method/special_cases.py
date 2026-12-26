"""Small linear programs for the special cases of the simplex method (Examples 6.2 to 6.7 of the book).

Minimization, an infeasible model, equality and "at least" constraints, an unbounded model and the two-phase example.
"""

import gamspy as gp

STATUS = {
    gp.ModelStatus.OptimalGlobal: "optimal",
    gp.ModelStatus.InfeasibleGlobal: "infeasible",
    gp.ModelStatus.InfeasibleNoSolution: "infeasible",
    gp.ModelStatus.Unbounded: "unbounded",
    gp.ModelStatus.UnboundedNoSolution: "unbounded",
}

# name: (sense, objective, [(coefficients, relation, right-hand side)])
CASES = {
    "minimization": ("min", (1, 2), [((1, 0), "<=", 10), ((0, 1), "<=", 8), ((1, 2), ">=", 8)]),
    "infeasible": ("max", (1, 1), [((1, 2), ">=", 12), ((2, 1), "<=", 8), ((1, 0), ">=", 5)]),
    "equality": ("max", (2, 5), [((1, 0), "<=", 8), ((0, 1), "<=", 6), ((3, 4), "=", 36)]),
    "at_least": ("max", (2, 5), [((1, 0), "<=", 8), ((0, 1), "<=", 6), ((3, 4), ">=", 12)]),
    "two_phase": ("min", (1, 1), [((2, 1), "<=", 8), ((1, 2), ">=", 4), ((2, 1), ">=", 4)]),
    "unbounded": ("max", (2, 5), [((1, 0), ">=", 8), ((0, 1), ">=", 6), ((3, 4), ">=", 36)]),
}


def solve_case(sense, cost, rows):
    m = gp.Container()
    j = gp.Set(m, "j", records=["x1", "x2"])
    c = gp.Set(m, "c", records=[f"c{k}" for k in range(1, len(rows) + 1)], description="constraints")
    at_most = gp.Set(m, "at_most", domain=c)
    at_least = gp.Set(m, "at_least", domain=c)
    equal = gp.Set(m, "equal", domain=c)
    for subset, relation in ((at_most, "<="), (at_least, ">="), (equal, "=")):
        subset.setRecords([f"c{k}" for k, row in enumerate(rows, 1) if row[1] == relation])
    matrix = [(f"c{k}", f"x{n}", value) for k, row in enumerate(rows, 1) for n, value in enumerate(row[0], 1)]
    a = gp.Parameter(m, "a", domain=[c, j], records=matrix)
    b = gp.Parameter(m, "b", domain=c, records=[(f"c{k}", row[2]) for k, row in enumerate(rows, 1)])
    p = gp.Parameter(m, "p", domain=j, records=list(zip(["x1", "x2"], cost)))
    x = gp.Variable(m, "x", type="positive", domain=j)

    le = gp.Equation(m, "le", domain=c)
    le[c].where[at_most[c]] = gp.Sum(j, a[c, j] * x[j]) <= b[c]
    ge = gp.Equation(m, "ge", domain=c)
    ge[c].where[at_least[c]] = gp.Sum(j, a[c, j] * x[j]) >= b[c]
    eq = gp.Equation(m, "eq", domain=c)
    eq[c].where[equal[c]] = gp.Sum(j, a[c, j] * x[j]) == b[c]

    equations = [equation for equation, subset in ((le, at_most), (ge, at_least), (eq, equal)) if len(subset)]
    model = gp.Model(m, "case", equations=equations, problem="LP", sense=sense, objective=gp.Sum(j, p[j] * x[j]))
    # Without presolve CPLEX tells infeasible and unbounded models apart.
    model.solve(solver="CPLEX", solver_options={"preind": 0})
    status = STATUS[model.status]
    if status != "optimal":
        return {"status": status}
    return {"status": status, "objective": model.objective_value, "point": list(x.toDict().values())}


def solve():
    return {name: solve_case(*case) for name, case in CASES.items()}


if __name__ == "__main__":
    print(solve())
