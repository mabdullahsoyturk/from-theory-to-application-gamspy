"""Run the original notebooks and scripts and return their namespaces.

The code is executed unmodified, with these exceptions: IPython magics and shell lines are dropped, plotting packages
are replaced by stubs, and Pyomo's SolverFactory always returns HiGHS with a zero gap (the notebooks ask for Gurobi or
GLPK). Codes written with gurobipy run with Gurobi; its size-limited license is sufficient for all but one of them.
The removed keywords lhs, sense and rhs of gurobipy's addConstr are translated to the current interface.
"""

import json
import os
import random
import sys
import tempfile
from pathlib import Path
from unittest import mock

import gurobipy
import networkx as nx
import numpy as np
import pyomo.environ as pyo

STUBS = (
    "matplotlib matplotlib.pyplot matplotlib.ticker matplotlib.image matplotlib.offsetbox matplotlib.patches "
    "matplotlib.patheffects matplotlib.axes matplotlib.axes._axes matplotlib.lines "
    "cartopy cartopy.crs cartopy.feature cartopy.mpl cartopy.io cartopy.io.shapereader "
    "cartopy.mpl.gridliner imageio PIL igraph"
)
for name in STUBS.split():
    sys.modules[name] = mock.MagicMock()
sys.modules["matplotlib.pyplot"].subplots.return_value = (mock.MagicMock(), mock.MagicMock())
sys.modules["matplotlib"].pyplot = sys.modules["matplotlib.pyplot"]
for name in [name for name in dir(nx) if name.startswith("draw")]:
    setattr(nx, name, mock.MagicMock())

original_add = gurobipy.Model.addConstr


def add_constraint(self, constr=None, name="", lhs=None, sense=None, rhs=None):
    """The keywords lhs, sense and rhs of addConstr were removed from gurobipy after the codes were written."""
    if constr is None:
        constr = {"<": lhs <= rhs, ">": lhs >= rhs, "=": lhs == rhs}[sense]
    return original_add(self, constr, name)


gurobipy.Model.addConstr = add_constraint
original_factory = pyo.SolverFactory


def highs(name, *args, **kwargs):
    solver = original_factory("appsi_highs")
    solver.options["mip_rel_gap"] = 0
    solver.options["threads"] = 2
    return solver


pyo.SolverFactory = highs


class Checkout:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def source(self, path):
        text = (self.root / path).read_text(encoding="utf-8")
        if path.endswith(".ipynb"):
            cells = [cell for cell in json.loads(text)["cells"] if cell["cell_type"] == "code"]
            text = "\n".join("".join(cell["source"]) for cell in cells)
        return "\n".join(line for line in text.splitlines() if not line.startswith(("%", "!")))

    def run(self, path, until=None, **space):
        """Execute a code file (up to the first line starting with `until`) in a temporary folder."""
        source = self.source(path)
        if until:
            source = source[: source.index("\n" + until) + 1]
        random.seed(0)
        np.random.seed(0)  # noqa: NPY002
        space = {"__name__": "upstream", **space}
        before, stdout = os.getcwd(), sys.stdout
        with tempfile.TemporaryDirectory() as folder, open(os.devnull, "w") as sink:
            for file in (self.root / path).parent.iterdir():
                if file.suffix in (".txt", ".xlsx"):
                    (Path(folder) / file.name).write_bytes(file.read_bytes())
            os.chdir(folder)
            sys.stdout = sink
            try:
                exec(compile(source, path, "exec"), space)
            finally:
                sys.stdout = stdout
                os.chdir(before)
        return space
