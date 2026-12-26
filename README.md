# From theORy to application in GAMSPy

GAMSPy translations of the models in the open textbook *From theORy to application: learning to optimize with
Operations Research in an interactive way* by Alessandro Bombelli, Bilge Atasoy, Stefano Fazi and Doris Boschma
(TU Delft OPEN, 2024, [doi.org/10.59490/tb.94](https://doi.org/10.59490/tb.94)): modeling techniques, the simplex method,
branch and bound, cutting planes, assignment and scheduling, packing, network problems, routing, two-stage stochastic
programming and the serious games.

Two sources are covered: the codes in the
[repository of the book](https://github.com/alessandroBombelli/From-theORy-to-application-learning-to-optimize-with-Operations-Research-in-an-interactive-way)
(Pyomo, gurobipy and PuLP) at commit `2ec8f650e2d6bac91e1cf5762dcfccea70034794`, and the numerical examples of the book
that have complete data but no code. This is an independent adaptation, not affiliated with or endorsed by the authors.

## Usage

```sh
uv sync
uv run python models/assignment_and_scheduling/p_median.py   # run one model
uv run pytest -n auto                                        # compare every model with its reference value
```

The solvers bundled with GAMSPy are sufficient. `miscellaneous/path_planning` and `network_problems/graph_coloring` need
a full or academic GAMSPy license because of their size.

## How the translations are checked

Each model defines `solve()`, which returns its results. The test suite compares them with `oracle/expected.json`:

- executed: the notebook or script of the book was run, with HiGHS in place of Gurobi or GLPK for the Pyomo models
- published: the solution is printed in the book, for examples without code
- derived: the data is complete but no solution is given; the value was computed by enumeration, dynamic programming or
  SciPy

```sh
uv run --group oracle python oracle/run_reference.py <checkout of the book's repository>
```

Where a model has several optimal solutions, only the objective is compared.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [assignment_and_scheduling/assignment_problem](models/assignment_and_scheduling/assignment_problem.py) | Assignment of three students to three projects, for two cost matrices (Example 9.1 of the book). | `Book/pdf, Example 9.1 and matrix (9.11)` | published |
| [assignment_and_scheduling/facility_location](models/assignment_and_scheduling/facility_location.py) | Uncapacitated facility location for two distance costs (facility location/main.ipynb). | `Codes/Assignment and scheduling problems/facility location/main.ipynb` | executed |
| [assignment_and_scheduling/group_assignment](models/assignment_and_scheduling/group_assignment.py) | Assignment of student groups to projects (Section 9.1.3 of the book, matrices (9.21) and (9.22)). | `Book/pdf, matrices (9.21) and (9.22)` | derived |
| [assignment_and_scheduling/p_median](models/assignment_and_scheduling/p_median.py) | p-median problem for p = 1 to 10 (p-median/main.ipynb). | `Codes/Assignment and scheduling problems/p-median/main.ipynb` | executed |
| [assignment_and_scheduling/parallel_machine_scheduling](models/assignment_and_scheduling/parallel_machine_scheduling.py) | Six jobs with deadlines on three machines (Parallel Machine Scheduling Problem (PMSP)/main.ipynb). | `Codes/Assignment and scheduling problems/Parallel Machine Scheduling Problem (PMSP)/main.ipynb` | executed |
| [assignment_and_scheduling/teaching_assistants](models/assignment_and_scheduling/teaching_assistants.py) | Six teaching assistants for three projects (Example_3Projects_6TAs/main.ipynb). | `Codes/Assignment and scheduling problems/Example_3Projects_6TAs/main.ipynb` | executed |
| [branch_and_bound/pizza_toppings](models/branch_and_bound/pizza_toppings.py) | Pizza toppings within a budget, solved by branch and bound (Codes/Branch & Bound (BB)/main.ipynb, Example 7.1). | `Codes/Branch & Bound (BB)/main.ipynb` | executed |
| [branch_and_bound/truck_fleet](models/branch_and_bound/truck_fleet.py) | Branch and bound on the truck fleet with higher prices (Section 7.3 of the book). | `Book/pdf, Section 7.3` | published |
| [branch_and_cut/gomory_cuts](models/branch_and_cut/gomory_cuts.py) | Gomory fractional cuts for a two-variable integer program (Section 8.2.1 of the book). | `Book/pdf, Section 8.2.1` | published |
| [branch_and_cut/small_integer_programs](models/branch_and_cut/small_integer_programs.py) | The two-variable integer programs that motivate cutting planes, with their relaxations (Chapter 8 of the book). | `Book/pdf, Sections 8.1 and 8.2` | derived |
| [miscellaneous/knight_shortest_path](models/miscellaneous/knight_shortest_path.py) | The knight on the way to the castle, a shortest path (Shortest Path with PuLP/SP_notebook.ipynb). | `Miscellaneous/Shortest Path with PuLP/SP.py` | executed |
| [miscellaneous/path_planning](models/miscellaneous/path_planning.py) | Paths of five robots on a grid without collisions (Miscellaneous/Path Planning/path_planning.py). | `Miscellaneous/Path Planning/path_planning.py` | executed |
| [modeling_techniques/aircraft_production](models/modeling_techniques/aircraft_production.py) | Two aircraft types with fixed costs and a shared assembly capacity (Example 4.7 of the book). | `Book/pdf, Example 4.7` | derived |
| [modeling_techniques/books_for_a_trip](models/modeling_techniques/books_for_a_trip.py) | Which books to pack: one bag, or two bags that may not mix genres (Examples 4.2 and 4.3 of the book). | `Book/pdf, Examples 4.2 and 4.3` | derived |
| [modeling_techniques/feasible_regions](models/modeling_techniques/feasible_regions.py) | Points restricted to one of several boxes with big-M constraints (Examples 4.5 and 4.6 of the book). | `Book/pdf, Examples 4.5 and 4.6` | published |
| [modeling_techniques/fertilizer_production](models/modeling_techniques/fertilizer_production.py) | Two fertilizers from two raw materials with a demand limit (Example 4.1 of the book). | `Book/pdf, Example 4.1` | derived |
| [network_problems/airport_itineraries](models/network_problems/airport_itineraries.py) | Fastest and cheapest itinerary from Venice to Los Angeles (Example 11.4 of the book, solved as shortest paths). | `Book/pdf, Example 11.4, Figure 11.11` | published |
| [network_problems/graph_coloring](models/network_problems/graph_coloring.py) | Coloring the map of the United States (Graph Coloring/main.py). | `Codes/Network problems/Graph Coloring/main.py` | executed |
| [network_problems/maximum_flow](models/network_problems/maximum_flow.py) | Maximum flow by arcs and by paths (Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb). | `Codes/Network problems/Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb` | executed |
| [network_problems/minimum_cost_flow](models/network_problems/minimum_cost_flow.py) | Minimum cost flow (Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb, first model). | `Codes/Network problems/Maximum Flow and Minimum Cost Flow (MCF) Problems/main.ipynb` | executed |
| [network_problems/minimum_spanning_tree](models/network_problems/minimum_spanning_tree.py) | Minimum spanning tree over six states (Minimum Spanning Tree (MST) Problem/main.ipynb). | `Codes/Network problems/Minimum Spanning Tree (MST) Problem/main.ipynb` | executed |
| [network_problems/shortest_path](models/network_problems/shortest_path.py) | Shortest path from Texas to North Carolina (Shortest Path (SP) Problem/main.ipynb). | `Codes/Network problems/Shortest Path (SP) Problem/main.ipynb` | executed |
| [network_problems/transportation_activation_costs](models/network_problems/transportation_activation_costs.py) | Transportation with activation costs (TP variant with activation costs/main.ipynb). | `Codes/Network problems/Transportation Problem (TP)/TP variant with activation costs/main.ipynb` | executed |
| [network_problems/transportation_problem](models/network_problems/transportation_problem.py) | Transportation problem with supply and demand ranges (Transportation Problem (TP)/main.ipynb). | `Codes/Network problems/Transportation Problem (TP)/main.ipynb` | executed |
| [network_problems/transportation_table](models/network_problems/transportation_table.py) | Balanced transportation problem of the table layout example (Table 12.1 of the book). | `Book/pdf, Table 12.1` | derived |
| [network_problems/water_network](models/network_problems/water_network.py) | Water network with two sources and one sink (Multiple Source Multiple Sink MCF/main.ipynb). | `Codes/Network problems/Maximum Flow and Minimum Cost Flow (MCF) Problems/Multiple Source Multiple Sink MCF/main.ipynb` | executed |
| [packing/bin_packing_2d](models/packing/bin_packing_2d.py) | Two-dimensional bin packing with rotation (2D Horizontal Bin Packing Problem (BPP)/main.ipynb). | `Codes/Packing problems/2D Horizontal Bin Packing Problem (BPP)/main.ipynb` | executed |
| [packing/cutting_stock](models/packing/cutting_stock.py) | Cutting stock with column generation (Cutting Stock Problem/cutting_stock_example.py). | `Codes/Packing problems/Cutting Stock Problem/cutting_stock_example.py` | executed |
| [packing/knapsack](models/packing/knapsack.py) | Knapsack with eight opponents, as a 0-1 and as a bounded problem (Example 10.1 of the book). | `Book/pdf, Example 10.1` | published |
| [routing/traveling_salesman](models/routing/traveling_salesman.py) | Traveling salesman problem with MTZ constraints (Example 13.1 of the book). | `Book/pdf, Example 13.1` | published |
| [routing/vehicle_routing](models/routing/vehicle_routing.py) | Capacitated vehicle routing with two vehicles (Example 13.2 of the book). | `Book/pdf, Example 13.2` | published |
| [serious_games/hills_and_brambles](models/serious_games/hills_and_brambles.py) | Through Hills and Brambles, a stochastic knapsack (Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf). | `Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf` | derived |
| [serious_games/monster_knapsack](models/serious_games/monster_knapsack.py) | The three levels of the knapsack card game (Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf). | `Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf` | derived |
| [serious_games/quest_scheduling](models/serious_games/quest_scheduling.py) | Sword, helmet and shield, a scheduling game (Serious games/Parallel Machine Scheduling Problem (PMSP)). | `Serious games/Parallel Machine Scheduling Problem (PMSP)/Code/main.py` | executed |
| [simplex_method/special_cases](models/simplex_method/special_cases.py) | Small linear programs for the special cases of the simplex method (Examples 6.2 to 6.7 of the book). | `Book/pdf, Section 6.1 and Examples 6.2 to 6.7` | published |
| [simplex_method/street_food_trucks](models/simplex_method/street_food_trucks.py) | Fleet of two truck types, for several values of the first objective coefficient (Example 6.1 of the book). | `Book/pdf, Example 6.1, Sections 6.1 and 6.5` | published |
| [stochastic_programming/modified_knapsack](models/stochastic_programming/modified_knapsack.py) | Two-stage knapsack with random opponents (Modified 0-1 KP/main.py). | `Codes/Two-stage stochastic programming/Modified 0-1 KP/main.py` | executed |
| [stochastic_programming/procurement](models/stochastic_programming/procurement.py) | Two-stage procurement of resources (Procurement 0f Resources/main.ipynb). | `Codes/Two-stage stochastic programming/Procurement 0f Resources/main.ipynb` | executed |

## Not translated

- `Codes/An introduction to graph theory/networkx crash course`: a networkx tutorial without an optimization model; the
  city data it reads is not in the repository.
- `Codes/Packing problems/0-1 KP`, `Codes/Routing problems`: the folders contain no code. The examples of the book on
  these topics are translated.
- `Serious games/Vehicle Routing Problem`: only a link to an online game.
- Formulations that the book gives in general form without data, among them the linearizations of Chapter 5, single
  machine scheduling, one-dimensional bin packing, and vehicle routing with time windows or split deliveries.
- Example 4.4 and the examples for cover and zero-half cuts, which consist of constraints without an objective.
- The hand calculations with the Hungarian method, the transportation simplex and the simplex tableaus. The problems
  themselves are translated.

## Remarks on the book and its codes

- Matrix (9.22): the book gives an optimal cost of 5 for three students and two projects; the optimum is 4.
- Example 6.2 prints Z = 4 at (0, 4), where the objective is 8. Example 6.6 prints 48 in the text; the final tableau has
  46, which is the objective at (8, 6).
- Example 4.1 lists 2 tons of raw material 2 per ton of fertilizer 1, while the formulation uses 1.
- Equation (12.48) prints a capacity of 5 for arc (4,5); the figure, the notebook and the printed solution use 8.
- Equations (14.31)-(14.32) print a coefficient of 2 for product A in resource R3; the printed solution belongs to 4.
- The matrices (11.9) and (11.10) leave out the flight from ORD to BOS shown in the figures.
- The transportation variant with activation costs multiplies the activation cost by the flow and never charges the binary
  variables. The model reproduces this and also solves the version that charges each active route once.
- In the parallel machine model the second ordering constraint of the notebook has no machine terms, unlike equation
  (9.69). The translation follows the notebook.
- `facility location/main.ipynb` uses a list `objective_p` that is only defined in the p-median notebook.
- The scheduling game uses 2 days for forging the helmet in the code and 3 days in the booklet; both give the same optimum.
- The night table for the second day of "Through Hills and Brambles" has no entry for the dice values 31 to 50.

## License and attribution

The book is licensed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/),
as stated in its front matter. The code repository has no separate license file. This repository is an adaptation of
both under the same license; see [LICENSE](LICENSE).

A. Bombelli, B. Atasoy, S. Fazi, D. Boschma: *From theORy to application: learning to optimize with Operations Research
in an interactive way*. TU Delft OPEN, 2024. https://doi.org/10.59490/tb.94

Changes were made: the models were rewritten for GAMSPy, data was moved into the models or `data/`, random instances were
frozen, and several models were extended as described in their docstrings. The adjacency list of the US states is
public-domain data by Gregg Lind.
