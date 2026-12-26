"""Record reference values in oracle/expected.json.

    python oracle/run_reference.py <checkout of the From-theORy-to-application repository>

executed()   runs the notebooks and scripts of the repository (see upstream.py)
published()  holds values printed in the book, for examples that have no code
derived()    computes values for data that the book, the notebooks or the games give without a solution, by
             enumeration, dynamic programming or a separate model solved with HiGHS through SciPy

No value comes from the GAMSPy models. The random data of data/*.json also comes from the original code or, for the card
game, from one draw described in models/serious_games/monster_knapsack.py.
"""

import json
import sys
import tempfile
from itertools import combinations, permutations, product
from pathlib import Path

import gurobipy
import highspy
import networkx as nx
import numpy as np
import pyomo.environ as pyo
from scipy.optimize import linprog
from upstream import Checkout

ROOT = Path(__file__).resolve().parent.parent
CODES = Checkout(sys.argv[1])
BOOK = "Book/pdf, "
SCHEDULING = "Codes/Assignment and scheduling problems/"
NETWORK = "Codes/Network problems/"
PACKING = "Codes/Packing problems/"
STOCHASTIC = "Codes/Two-stage stochastic programming/"
MISC = "Miscellaneous/"
CARDS = "Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf"
entries = {}


def add(model, source, kind, expected, note=None):
    entry = {"source": source, "kind": kind}
    if note:
        entry["note"] = note
    entries[f"models/{model}.py"] = {**entry, "expected": expected}


def value(model):
    """Objective of a solved gurobipy or Pyomo model."""
    if isinstance(model, gurobipy.Model):
        assert model.Status == gurobipy.GRB.OPTIMAL
        return model.ObjVal
    return pyo.value(next(model.component_objects(pyo.Objective)))


def executed():
    path = "Codes/Branch & Bound (BB)/main.ipynb"
    run = CODES.run(path)
    nodes = {f"node_{k}": value(run[f"node_{k}_model"]) for k in range(1, 7)}
    toppings = range(12)
    one_meat = max(
        sum(run["S"][t] for t in chosen)
        for size in range(13)
        for chosen in combinations(toppings, size)
        if sum(run["C"][t] for t in chosen) <= 7 and sum(t in (4, 5, 6, 7) for t in chosen) <= 1
    )
    add(
        "branch_and_bound/pizza_toppings",
        path,
        "executed",
        {"objective": value(run["model"]), "root": value(run["root_node_model"]), **nodes, "one_meat": one_meat},
        "one_meat is the extension proposed in Chapter 7 without a solution; its reference is an enumeration.",
    )

    path = SCHEDULING + "Example_3Projects_6TAs/main.ipynb"
    add(
        "assignment_and_scheduling/teaching_assistants",
        path,
        "executed",
        {"objective": value(CODES.run(path)["model"])},
    )
    path = SCHEDULING + "Parallel Machine Scheduling Problem (PMSP)/main.ipynb"
    add(
        "assignment_and_scheduling/parallel_machine_scheduling",
        path,
        "executed",
        {"objective": value(CODES.run(path)["model"])},
    )
    path = SCHEDULING + "p-median/main.ipynb"
    run = CODES.run(path)
    add(
        "assignment_and_scheduling/p_median",
        path,
        "executed",
        {"objective": value(run["model"]), "distances_rounded": [float(v) for v in run["objective_p"]]},
        "The notebook rounds the values of p = 1 to 10 to one decimal.",
    )
    save_places("p_median", run)
    path = SCHEDULING + "facility location/main.ipynb"
    run = CODES.run(path, objective_p=[])
    add(
        "assignment_and_scheduling/facility_location",
        path,
        "executed",
        {
            "cost_500": value(run["model"]),
            "open_500": run["used_facilities"],
            "cost_200_rounded": run["objective_p"][0],
        },
        "The notebook appends to objective_p without defining it; an empty list is passed in. Saved output: 147296.7.",
    )
    save_places("facility_location", run)

    path = PACKING + "Cutting Stock Problem/cutting_stock_example.py"
    run = CODES.run(path)
    add(
        "packing/cutting_stock",
        path,
        "executed",
        {"objective": value(run["master"]), "relaxation": value(run["linear_relaxation"])},
    )
    path = PACKING + "2D Horizontal Bin Packing Problem (BPP)/main.ipynb"
    add("packing/bin_packing_2d", path, "executed", {"objective": value(CODES.run(path)["model"])})

    path = NETWORK + "Graph Coloring/main.py"
    run = CODES.run(path, until="consecutive_colors = True")
    model = run["model"]
    model.consecutive = pyo.Constraint(
        model.colors, rule=lambda m, c: m.y[c] <= m.y[c - 1] if c > 0 else pyo.Constraint.Skip
    )
    pyo.SolverFactory("gurobi").solve(model)
    add(
        "network_problems/graph_coloring",
        path,
        "executed",
        {"objective": value(model), "edges": len(run["E"])},
        "The model is built by the script; the loop that adds consecutive_colors is repeated in the reference script "
        "because the plotting code after it needs a map package.",
    )
    save("adjacent_states", run["adj_dict"])

    path = NETWORK + "Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb"
    add("network_problems/minimum_cost_flow", path, "executed", {"objective": value(first_model(path))})
    flow = value(CODES.run(path)["model"])
    add(
        "network_problems/maximum_flow",
        path,
        "executed",
        {"objective": flow, "path_formulation": flow},
        "The path formulation is described in Section 12.3 of the book, with the same optimum of 7.",
    )
    path = NETWORK + "Maximum Flow and Minimum Cost Flow (MCF) Problems/Multiple Source Multiple Sink MCF/main.ipynb"
    add(
        "network_problems/water_network",
        path,
        "executed",
        {"objective": value(CODES.run(path)["model"])},
        "Equation (12.48) of the book prints a capacity of 5 for pipe (4,5); figure, notebook and solution use 8.",
    )
    path = NETWORK + "Shortest Path (SP) Problem/main.ipynb"
    add("network_problems/shortest_path", path, "executed", {"objective": value(CODES.run(path)["model"])})
    path = NETWORK + "Minimum Spanning Tree (MST) Problem/main.ipynb"
    length = value(CODES.run(path)["model"])
    add(
        "network_problems/minimum_spanning_tree",
        path,
        "executed",
        {"objective": length, "generated_constraints": length},
        "The variant with constraints added on demand is described in the book and has the same optimum.",
    )
    path = NETWORK + "Transportation Problem (TP)/main.ipynb"
    add(
        "network_problems/transportation_problem",
        path,
        "executed",
        {"objective": value(CODES.run(path)["model"]), "balanced": 1670},
        "balanced is the solution of Table 12.2 printed in the book.",
    )
    path = NETWORK + "Transportation Problem (TP)/TP variant with activation costs/main.ipynb"
    run = CODES.run(path)
    unit, activation = run["C_sd"], run["activation_costs"]
    save(
        "activation_costs",
        {
            name: [[str(s), str(d), float(v)] for (s, d), v in table.items()]
            for name, table in (("unit_cost", unit), ("activation_cost", activation))
        },
    )
    add(
        "network_problems/transportation_activation_costs",
        path,
        "executed",
        {"objective": value(run["model"]), "fixed_charge": fixed_charge(run)},
        "numpy seed 0 (the notebook sets none). The notebook multiplies the activation cost by the flow and leaves the "
        "binary variables out of the objective. fixed_charge pays it once per route; its reference enumerates the "
        "active routes with SciPy.",
    )

    path = STOCHASTIC + "Procurement 0f Resources/main.ipynb"
    run = CODES.run(path)
    add(
        "stochastic_programming/procurement",
        path,
        "executed",
        {
            "objective": value(run["model"]),
            "deterministic": value(run["model_det"]),
            "profit_with_deterministic_plan": {f"s{k}": value(run[f"model_det_s{k}"]) for k in (1, 2, 3)},
            "purchases": {"R1": 110, "R2": 113.33333333333333, "R3": 166.66666666666666},
            "deterministic_purchases": {"R1": 125, "R2": 118, "R3": 184},
            "wait_and_see": {"s1": 650, "s2": 460, "s3": 410},
            "vss": 28.75,
            "evpi": 82.5,
        },
        "Purchases, wait-and-see values, VSS and EVPI are printed in Example 14.1. Equations (14.31)-(14.32) of the "
        "book print a coefficient of 2 instead of 4 for product A in resource R3.",
    )
    path = STOCHASTIC + "Modified 0-1 KP/main.py"
    stochastic = value(CODES.run(path, until="solution_vec = []")["model"])
    informed = sorted(CODES.run(path)["solution_vec"])
    add(
        "stochastic_programming/modified_knapsack",
        path,
        "executed",
        {
            "objective": stochastic,
            "wait_and_see": informed,
            "evpi": sum(informed) / len(informed) - stochastic,
            "first_stage_1238": two_stage_knapsack(COINS_LIFE, [1, 2, 3, 8], pairs([4, 5, 6, 7]), 15),
        },
        "first_stage_1238 is a variation suggested in the text; its reference is an enumeration.",
    )

    path = MISC + "Shortest Path with PuLP/SP.py"
    run = CODES.run(path, until="E_solution")
    save("knight_network", [[*row[:3], float(row[3])] for row in run["E"].values()])
    add("miscellaneous/knight_shortest_path", path, "executed", {"objective": value(run["model"])})
    path = MISC + "Path Planning/path_planning.py"
    add(
        "miscellaneous/path_planning",
        path,
        "executed",
        {"objective": robots(CODES.run(path, until="model.setParam('MIPGap'"))},
        "The model exceeds the size limit of the free Gurobi license and is hard to solve as written. "
        "It was exported, extended by the redundant equations 'a robot is where its last move ended' and solved with "
        "HiGHS.",
    )
    path = "Serious games/Parallel Machine Scheduling Problem (PMSP)/Code/main.py"
    add(
        "serious_games/quest_scheduling",
        path,
        "executed",
        {"objective": value(CODES.run(path)["model"]), "booklet": 1 + job_shop([[3, 2, 2], [3, 4, 1], [0, 4, 3]])},
        "The code gives the helmet 2 days of forging, the booklet 3. The booklet data was checked by enumerating the "
        "sequences of all craftspeople.",
    )


def first_model(path):
    """First Pyomo model of a notebook that reuses the name `model`."""
    source = CODES.source(path)
    space = {}
    start = source.index("model = ConcreteModel()")
    end = source.index("solver.solve(model)", start) + len("solver.solve(model)")
    exec("from pyomo.environ import *\n" + source[start:end], space)
    return space["model"]


def robots(run):
    z, w, model = run["z"], run["w"], run["model"]
    for r, t, n in product(run["R"], run["T"][:-1], run["N"]):
        model.addConstr(z[r, n, t + 1] == gurobipy.quicksum(w[r, t, o, n] for o in run["N_moves"][n]))
    solver = highspy.Highs()
    solver.setOptionValue("output_flag", False)
    solver.setOptionValue("threads", 2)  # as in upstream.py, HiGHS has one thread pool per process
    solver.setOptionValue("mip_rel_gap", 0.0)
    with tempfile.TemporaryDirectory() as folder:
        file = str(Path(folder) / "robots.mps")
        model.write(file)
        solver.readModel(file)
    solver.run()
    assert solver.getModelStatus() == highspy.HighsModelStatus.kOptimal
    return solver.getInfo().objective_function_value


def fixed_charge(run):
    routes = list(run["C_sd"])
    cost = np.array([run["C_sd"][route] for route in routes], dtype=float)
    rows, limits = [], []
    for side, low, high in ((0, run["S_minus"], run["S_plus"]), (1, run["D_minus"], run["D_plus"])):
        for node in low:
            row = [float(route[side] == node) for route in routes]
            rows += [row, [-v for v in row]]
            limits += [high[node], -low[node]]
    best = np.inf
    for active in product([0, 1], repeat=len(routes)):
        result = linprog(cost, A_ub=rows, b_ub=limits, bounds=[(0, run["M"] * a) for a in active])
        if result.status == 0:
            best = min(best, result.fun + sum(run["activation_costs"][r] for r, a in zip(routes, active) if a))
    return best


def job_shop(jobs):
    """Makespan of a job shop where operation k of every job runs on machine k (all jobs in the same direction)."""
    best = np.inf
    for orders in product(permutations(range(len(jobs))), repeat=3):
        ready_job, finish = [0] * len(jobs), 0
        for machine, order in enumerate(orders):
            free = 0
            for job in order:
                free = max(free, ready_job[job]) + jobs[job][machine]
                ready_job[job] = free
            finish = max(finish, free)
        best = min(best, finish)
    return best


COINS_LIFE = {1: (5, 2), 2: (17, 5), 3: (15, 4), 4: (19, 5), 5: (55, 14), 6: (8, 2), 7: (8, 2), 8: (32, 7)}


def pairs(items):
    chosen = list(combinations(items, 2))
    return [(pair, 1 / len(chosen)) for pair in chosen]


def best_subset(items, coins, capacity):
    return max(
        sum(coins[i][0] for i in chosen)
        for size in range(len(items) + 1)
        for chosen in combinations(items, size)
        if sum(coins[i][1] for i in chosen) <= capacity
    )


def two_stage_knapsack(coins, first, scenarios, capacity):
    best = 0
    for size in range(len(first) + 1):
        for chosen in combinations(first, size):
            left = capacity - sum(coins[i][1] for i in chosen)
            if left >= 0:
                later = sum(p * best_subset(items, coins, left) for items, p in scenarios)
                best = max(best, sum(coins[i][0] for i in chosen) + later)
    return best


def published():
    add(
        "modeling_techniques/feasible_regions",
        BOOK + "Examples 4.5 and 4.6",
        "published",
        {"objective": 6, "point": [2, 4], "objective_1_4": 13, "point_1_4": [5, 2], "one_of_three": 5},
        "Example 4.5 prints both solutions. Example 4.6 has none; one_of_three is the minimum over the three corners.",
    )
    add(
        "simplex_method/street_food_trucks",
        BOOK + "Example 6.1, Sections 6.1 and 6.5",
        "published",
        {
            "objective": 38,
            "trucks": [4, 6],
            "coefficient_4": 47,
            "trucks_coefficient_4": [8, 3],
            "coefficient_15/4": 45,
        },
    )
    add(
        "simplex_method/special_cases",
        BOOK + "Section 6.1 and Examples 6.2 to 6.7",
        "published",
        {
            "minimization": {"status": "optimal", "objective": 8},
            "infeasible": {"status": "infeasible"},
            "equality": {"status": "optimal", "objective": 38, "point": [4, 6]},
            "at_least": {"status": "optimal", "objective": 46, "point": [8, 6]},
            "two_phase": {"status": "optimal", "objective": 8 / 3, "point": [4 / 3, 4 / 3]},
            "unbounded": {"status": "unbounded"},
        },
        "Example 6.2 prints Z = 4 at the point (0, 4), where the objective x1 + 2 x2 is 8. Example 6.6 prints 48 in "
        "the text and 46 in the final tableau; at (8, 6) the objective is 46.",
    )
    add(
        "branch_and_bound/truck_fleet",
        BOOK + "Section 7.3",
        "published",
        {"objective": 34, "trucks": [2, 6], "root": 246 / 7, "nodes": [246 / 7, 34, 103 / 3, 229 / 7, None]},
        "The book prints the node values rounded: 35.14, 34, 34.33, 32.71 and an infeasible node.",
    )
    add(
        "branch_and_cut/gomory_cuts",
        BOOK + "Section 8.2.1",
        "published",
        {"objective": 40, "point": [5, 0], "relaxation": 41.25, "first_cut": [[3, 2], 15]},
    )
    add(
        "assignment_and_scheduling/assignment_problem",
        BOOK + "Example 9.1 and matrix (9.11)",
        "published",
        {"objective": 9, "example_9_1": 9, "matrix_9_11": 13},
    )
    add(
        "packing/knapsack",
        BOOK + "Example 10.1",
        "published",
        {"objective": 63, "defeated": [3, 6, 7, 8], "bounded": 63},
    )
    add(
        "network_problems/airport_itineraries",
        BOOK + "Example 11.4, Figure 11.11",
        "published",
        {
            "objective": 14.0,
            "fastest": ["VCE", "MXP", "BOS", "LAX"],
            "fare": 1120,
            "cheapest": ["VCE", "AMS", "JFK", "LAX"],
        },
        "The book prints the itineraries; the totals are the sums of the printed times and fares. The flight ORD-BOS "
        "is in the figure but missing in matrices (11.9) and (11.10); it does not change the solution.",
    )
    add(
        "routing/traveling_salesman",
        BOOK + "Example 13.1",
        "published",
        {"objective": 138},
        "The tour can be driven in both directions.",
    )
    add("routing/vehicle_routing", BOOK + "Example 13.2", "published", {"objective": 150})


def derived():
    material = linprog([-50, -15], A_ub=[[2, 1], [1, 1]], b_ub=[1500, 1200], bounds=[(0, 500), (0, None)])
    add(
        "modeling_techniques/fertilizer_production",
        BOOK + "Example 4.1",
        "derived",
        {"objective": -material.fun, "production": {"F1": material.x[0], "F2": material.x[1]}},
        "SciPy. The book formulates the model without a solution. Its data list gives 2 tons of raw material 2 per ton "
        "of fertilizer 1, the formulation 1; the formulation is used.",
    )
    weight, rating = [1.1, 0.8, 0.6, 0.9, 1.0, 1.2], [4.8, 4.6, 4.9, 4.2, 4.7, 4.8]

    def fits(books, capacity, separate):
        return sum(weight[b] for b in books) <= capacity + 1e-9 and not (separate and len({b % 2 for b in books}) > 1)

    one, two = 0, 0
    for places in product(range(3), repeat=6):  # 0: left at home
        bags = [[b for b in range(6) if places[b] == bag] for bag in (1, 2)]
        score = sum(rating[b] for b in bags[0] + bags[1])
        if not bags[1] and fits(bags[0], 3, False):
            one = max(one, score)
        if fits(bags[0], 2.2, True) and fits(bags[1], 2.3, True):
            two = max(two, score)
    add(
        "modeling_techniques/books_for_a_trip",
        BOOK + "Examples 4.2 and 4.3",
        "derived",
        {"objective": one, "two_bags": two},
        "Enumeration; the book prints no solution.",
    )
    profit = max(
        110 * a + 340 * b - 1000 * (a > 0) - 5000 * (b > 0) for a in range(91) for b in range(61) if a + b <= 120
    )
    add(
        "modeling_techniques/aircraft_production",
        BOOK + "Example 4.7",
        "derived",
        {"objective": profit},
        "Enumeration; the book prints no solution.",
    )
    programs = {
        "extra_corner": ([1, 1], [[1, 0], [1, 2], [-1, 2]], [2, 4, 2]),
        "fractional_bounds": ([1, 1], [[1, 0], [0, 1]], [2.5, 3.5]),
        "triangle": ([0, 1], [[3, 2], [-3, 2]], [6, 0]),
    }
    add(
        "branch_and_cut/small_integer_programs",
        BOOK + "Sections 8.1 and 8.2",
        "derived",
        {
            name: {
                "relaxation": -linprog(-np.array(c), A_ub=a, b_ub=b).fun,
                "integer": max(np.dot(c, x) for x in product(range(9), repeat=2) if np.all(np.dot(a, x) <= b)),
            }
            for name, (c, a, b) in programs.items()
        },
        "SciPy for the relaxations, enumeration for the integer programs.",
    )
    groups, uneven = np.array([[4, 3, 2, 3, 3, 5], [2, 5, 6, 1, 2, 4]]), np.array([[2, 1, 4], [1, 4, 2]])

    def cheapest(cost, capacity):
        choices = product(range(len(cost)), repeat=cost.shape[1])
        return min(
            sum(cost[p][s] for s, p in enumerate(choice))
            for choice in choices
            if all(choice.count(p) <= capacity for p in range(len(cost)))
        )

    add(
        "assignment_and_scheduling/group_assignment",
        BOOK + "matrices (9.21) and (9.22)",
        "derived",
        {"objective": cheapest(groups, 3), "groups": cheapest(groups, 3), "uneven": cheapest(uneven, 2)},
        "Enumeration. The book prints an optimum of 5 for (9.22), with students 1 and 2 on project 1 and student 3 "
        "on project 2. Student 1 on project 2, student 2 on project 1 and student 3 on project 2 costs 4.",
    )
    cost = np.array([[5, 3, 8, 9], [6, 4, 5, 3], [9, 8, 7, 6]])
    rows = [np.eye(3)[[i]].T @ np.ones((1, 4)) for i in range(3)] + [np.ones((3, 1)) @ np.eye(4)[[j]] for j in range(4)]
    table = linprog(cost.ravel(), A_eq=[row.ravel() for row in rows], b_eq=[40, 50, 60, 30, 35, 40, 45])
    add(
        "network_problems/transportation_table",
        BOOK + "Table 12.1",
        "derived",
        {"objective": table.fun},
        "SciPy. The table of the book only shows a feasible solution.",
    )
    cards = json.loads((ROOT / "data" / "monster_cards.json").read_text())
    monsters = cards["monsters"]
    level_1 = {k: (v["gold"], v["life"]) for k, v in monsters.items() if v["level"] == 1}
    add(
        "serious_games/monster_knapsack",
        CARDS,
        "derived",
        {
            "objective": best_subset(list(level_1), level_1, 15),
            "level_2": card_level([monsters[k] for k in cards["level_2"]], 25, [None]),
            "level_3": card_level([monsters[k] for k in cards["level_3"]], 50, [None, "Fey", "Dragon", "Fiend"]),
        },
        "Enumeration and dynamic programming. The cards say that level 1 yields at least 60 coins.",
    )
    coins = {k: (v["gold"], v["life"]) for k, v in monsters.items()}
    undead = [(("33", "51"), 0.15), (("33", "40"), 0.15), (("33", "36"), 0.2)]
    undead += [(("40", "51"), 0.15), (("51", "36"), 0.15), (("40", "36"), 0.2)]
    swamp = [(("56", "58"), 0.15), (("56", "62"), 0.15), (("31", "58"), 0.2)]
    swamp += [(("31", "62"), 0.15), (("9", "58"), 0.15), (("9", "62"), 0.2)]
    day_1 = two_stage_knapsack(coins, ["5", "7", "12", "61", "32"], undead, 20)
    day_2 = two_stage_knapsack(coins, ["25", "30", "37", "52", "39", "49", "23", "35", "53", "57"], swamp, 20)
    add(
        "serious_games/hills_and_brambles",
        CARDS,
        "derived",
        {"objective": day_1 + day_2, "day_1": day_1, "day_2": day_2},
        "Enumeration. The night table of the second day has no entry for 31-50; Goo of Despair and Frostian is used.",
    )


def card_level(cards, life, armors):
    """Best gold: dynamic program over the monster types, life points counted in halves."""
    best = 0
    for armor in armors:
        gold = np.zeros(2 * life + 1)
        for kind in sorted({card["type"] for card in cards}):
            group = [(c["life"] if kind == armor else 2 * c["life"], c["gold"]) for c in cards if c["type"] == kind]
            result = gold.copy()
            for need, value in group:  # one monster of this type
                if need <= 2 * life:
                    result[need:] = np.maximum(result[need:], gold[: len(gold) - need] + value)
            if kind in ("Humanoid", "Ooze", "Beast", "Undead", "Giant"):  # any number, with the weapon
                many = gold - 10
                for need, value in group:
                    if need <= 2 * life:
                        many[need:] = np.maximum(many[need:], many[: len(many) - need].copy() + value)
                result = np.maximum(result, many)
            gold = result
        best = max(best, gold.max() - 30 * (armor is not None))
    return best


def check_networks():
    """Independent check of the spanning tree with networkx."""
    run = CODES.run(NETWORK + "Minimum Spanning Tree (MST) Problem/main.ipynb")
    graph = nx.Graph()
    graph.add_weighted_edges_from((a, b, km) for (a, b), km in run["E"].items())
    tree = nx.minimum_spanning_tree(graph).size(weight="weight")
    assert tree == entries["models/network_problems/minimum_spanning_tree.py"]["expected"]["objective"]


def save(name, data):
    (ROOT / "data" / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n")


def save_places(name, run):
    tables = {"customers": run["N"], "facilities": run["F"]}
    save(name, {t: {str(k): {a: float(b) for a, b in v.items()} for k, v in r.items()} for t, r in tables.items()})


def plain(item):
    return item.item() if hasattr(item, "item") else item


if __name__ == "__main__":
    executed()
    published()
    derived()
    check_networks()
    target = ROOT / "oracle" / "expected.json"
    target.write_text(json.dumps(dict(sorted(entries.items())), indent=1, default=plain) + "\n")
    print(len(entries), "models")
