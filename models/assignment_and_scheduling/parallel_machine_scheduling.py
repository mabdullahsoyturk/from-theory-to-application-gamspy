"""Six jobs with deadlines on three machines (Parallel Machine Scheduling Problem (PMSP)/main.ipynb).

Example 9.3 of the book. As in the notebook, y[i, j] = 1 puts job i before job j if both run on the same machine,
and y[i, j] = 0 puts j before i on whatever machines they run.
"""

import gamspy as gp

JOBS = {"1": (3, 5), "2": (3, 3), "3": (4, 7), "4": (1, 4), "5": (6, 6), "6": (3, 10)}  # processing time, deadline
PRECEDENCE = [("1", "3"), ("2", "4"), ("5", "6")]
BIG_M = 200


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(JOBS), description="jobs")
    j = gp.Alias(m, "j", i)
    k = gp.Set(m, "k", records=["1", "2", "3"], description="machines")
    before = gp.Set(m, "before", domain=[i, i], records=PRECEDENCE)
    pair = gp.Set(m, "pair", domain=[i, i], description="pairs i < j without given precedence")
    pair[i, j] = (gp.Ord(i) < gp.Ord(j)) & ~before[i, j]
    p = gp.Parameter(m, "p", domain=i, records=[(job, v[0]) for job, v in JOBS.items()], description="processing time")
    d = gp.Parameter(m, "d", domain=i, records=[(job, v[1]) for job, v in JOBS.items()], description="deadline")

    t = gp.Variable(m, "t", type="positive", domain=i, description="start time")
    c = gp.Variable(m, "c", type="positive", domain=i, description="completion time")
    c_max = gp.Variable(m, "c_max", type="positive", description="makespan")
    y = gp.Variable(m, "y", type="binary", domain=[i, i], description="order of two jobs")
    x = gp.Variable(m, "x", type="binary", domain=[i, k], description="job i runs on machine k")
    t.up[i] = d[i] - p[i]
    c.up[i] = d[i]

    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(k, x[i, k]) == 1
    completion = gp.Equation(m, "completion", domain=i)
    completion[i] = c[i] >= t[i] + p[i]
    makespan = gp.Equation(m, "makespan", domain=i)
    makespan[i] = c_max >= c[i]
    first = gp.Equation(m, "first", domain=[i, j, k])
    first[pair[i, j], k] = t[i] + p[i] - t[j] + BIG_M * (y[i, j] + x[i, k] + x[j, k]) <= 3 * BIG_M
    second = gp.Equation(m, "second", domain=[i, j])
    second[pair[i, j]] = t[j] + p[j] - t[i] - BIG_M * y[i, j] <= 0
    given = gp.Equation(m, "given", domain=[i, j])
    given[before[i, j]] = t[i] + p[i] <= t[j]

    model = gp.Model(m, "pmsp", equations=m.getEquations(), problem="MIP", sense="min", objective=c_max)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return {"objective": model.objective_value}


if __name__ == "__main__":
    print(solve())
