"""Six teaching assistants for three projects (Example_3Projects_6TAs/main.ipynb).

Example 9.2 of the book: every project needs two assistants, so each project appears twice in the cost matrix.
"""

import gamspy as gp

COST = [[2, 1, 4, 3, 7, 5], [1, 4, 2, 1, 4, 9], [3, 2, 5, 3, 6, 4]]  # project x assistant


def solve():
    m = gp.Container()
    p = gp.Set(m, "p", records=[str(k) for k in range(1, 7)], description="projects, 4-6 are copies of 1-3")
    a = gp.Set(m, "a", records=[str(k) for k in range(1, 7)], description="teaching assistants")
    cost = gp.Parameter(
        m, "cost", domain=[p, a], records=[(str(i + 1), str(j + 1), COST[i % 3][j]) for i in range(6) for j in range(6)]
    )
    x = gp.Variable(m, "x", type="binary", domain=[p, a], description="assistant a works on project p")

    project = gp.Equation(m, "project", domain=p)
    project[p] = gp.Sum(a, x[p, a]) == 1
    assistant = gp.Equation(m, "assistant", domain=a)
    assistant[a] = gp.Sum(p, x[p, a]) == 1

    model = gp.Model(
        m,
        "assistants",
        equations=[project, assistant],
        problem="MIP",
        sense="min",
        objective=gp.Sum([p, a], cost[p, a] * x[p, a]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
