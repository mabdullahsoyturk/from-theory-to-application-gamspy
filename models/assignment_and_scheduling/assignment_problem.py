"""Assignment of three students to three projects, for two cost matrices (Example 9.1 of the book)."""

import gamspy as gp

COSTS = {"example_9_1": [[7, 5, 3], [4, 8, 10], [7, 2, 9]], "matrix_9_11": [[3, 5, 8], [3, 9, 6], [8, 4, 5]]}


def assign(matrix):
    m = gp.Container()
    labels = [str(k) for k in range(1, len(matrix) + 1)]
    i = gp.Set(m, "i", records=labels, description="students")
    j = gp.Set(m, "j", records=labels, description="projects")
    cost = gp.Parameter(
        m, "cost", domain=[i, j], records=[(a, b, matrix[int(a) - 1][int(b) - 1]) for a in labels for b in labels]
    )
    x = gp.Variable(m, "x", type="positive", domain=[i, j], description="1 if student i does project j")

    student = gp.Equation(m, "student", domain=i)
    student[i] = gp.Sum(j, x[i, j]) == 1
    project = gp.Equation(m, "project", domain=j)
    project[j] = gp.Sum(i, x[i, j]) == 1

    model = gp.Model(
        m,
        "assignment",
        equations=[student, project],
        problem="LP",  # the constraint matrix is totally unimodular
        sense="min",
        objective=gp.Sum([i, j], cost[i, j] * x[i, j]),
    )
    model.solve()
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    values = {name: assign(matrix) for name, matrix in COSTS.items()}
    return {"objective": values["example_9_1"], **values}


if __name__ == "__main__":
    print(solve())
