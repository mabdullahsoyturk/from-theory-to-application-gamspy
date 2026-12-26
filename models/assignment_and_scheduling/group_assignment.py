"""Assignment of student groups to projects (Section 9.1.3 of the book, matrices (9.21) and (9.22)).

(9.21): six students and two projects with three students each. (9.22): three students and two projects; each project
can take two students, and a dummy student at no cost absorbs the unused place.
"""

import gamspy as gp

GROUPS = [[4, 3, 2, 3, 3, 5], [2, 5, 6, 1, 2, 4]]  # project x student, matrix (9.21)
UNEVEN = [[2, 1, 4], [1, 4, 2]]  # project x student, matrix (9.22)


def assign(matrix, row_total, column_total):
    """Transportation-type assignment: rows and columns with given numbers of assignments."""
    m = gp.Container()
    rows, columns = range(len(matrix)), range(len(matrix[0]))
    i = gp.Set(m, "i", records=[f"i{k}" for k in rows])
    j = gp.Set(m, "j", records=[f"j{k}" for k in columns])
    cost = gp.Parameter(
        m, "cost", domain=[i, j], records=[(f"i{a}", f"j{b}", matrix[a][b]) for a in rows for b in columns]
    )
    x = gp.Variable(m, "x", type="binary", domain=[i, j])
    row = gp.Equation(m, "row", domain=i)
    row[i] = gp.Sum(j, x[i, j]) == row_total
    column = gp.Equation(m, "column", domain=j)
    column[j] = gp.Sum(i, x[i, j]) == column_total
    model = gp.Model(
        m,
        "assignment",
        equations=[row, column],
        problem="MIP",
        sense="min",
        objective=gp.Sum([i, j], cost[i, j] * x[i, j]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    groups = assign(GROUPS, row_total=3, column_total=1)
    copies = [[*row, 0] for row in UNEVEN for _ in range(2)]
    return {"objective": groups, "groups": groups, "uneven": assign(copies, row_total=1, column_total=1)}


if __name__ == "__main__":
    print(solve())
