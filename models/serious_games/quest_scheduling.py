"""Sword, helmet and shield, a scheduling game (Serious games/Parallel Machine Scheduling Problem (PMSP)).

Eight tasks on three craftspeople, each task on a given one. Time starts at day 1, so the objective is the day on
which everything is ready; the work itself takes one day less. "booklet" uses the forging time of the helmet stated
in PMSP_serious_game.pdf, 3 days instead of the 2 days in the code.
"""

import gamspy as gp

DAYS = {"1": 3, "2": 2, "3": 2, "4": 2, "5": 4, "6": 1, "7": 4, "8": 3}
PRECEDENCE = [("1", "2"), ("2", "3"), ("4", "5"), ("5", "6"), ("7", "8")]
CRAFT = {"Ironsmith": ["1", "4"], "Carpenter": ["2", "5", "7"], "Ceramist": ["3", "6", "8"]}
DEADLINE, BIG_M = 20, 200


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=list(DAYS), description="tasks")
    j = gp.Alias(m, "j", i)
    k = gp.Set(m, "k", records=list(CRAFT), description="craftspeople")
    before = gp.Set(m, "before", domain=[i, i], records=PRECEDENCE)
    pair = gp.Set(m, "pair", domain=[i, i], description="pairs i < j without given precedence")
    pair[i, j] = (gp.Ord(i) < gp.Ord(j)) & ~before[i, j]
    p = gp.Parameter(m, "p", domain=i, records=list(DAYS.items()), description="duration")
    t = gp.Variable(m, "t", type="positive", domain=i, description="start day")
    c = gp.Variable(m, "c", type="positive", domain=i, description="completion")
    c_max = gp.Variable(m, "c_max", type="positive", description="everything is ready")
    y = gp.Variable(m, "y", type="binary", domain=[i, i], description="order of two tasks")
    x = gp.Variable(m, "x", type="binary", domain=[i, k], description="task i is done by k")
    c.up[i] = DEADLINE
    for name, tasks in CRAFT.items():
        for task in tasks:
            x.fx[task, name] = 1

    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(k, x[i, k]) == 1
    first_day = gp.Equation(m, "first_day", domain=i)
    first_day[i] = t[i] >= 1
    last_start = gp.Equation(m, "last_start", domain=i)
    last_start[i] = t[i] <= DEADLINE - p[i]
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

    model = gp.Model(m, "quest", equations=m.getEquations(), problem="MIP", sense="min", objective=c_max)
    values = []
    for forging in (2, 3):
        p["4"] = forging
        model.solve(options=gp.Options(relative_optimality_gap=0))
        assert model.status == gp.ModelStatus.OptimalGlobal
        values.append(model.objective_value)
    return {"objective": values[0], "booklet": values[1]}


if __name__ == "__main__":
    print(solve())
