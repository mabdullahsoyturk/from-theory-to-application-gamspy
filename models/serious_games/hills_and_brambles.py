"""Through Hills and Brambles, a stochastic knapsack (Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf).

Two independent days with 20 usable life points each. The day encounters are known; which pair of monsters appears at
night is only known by its probability. The table of the second day has no entry for the dice values 31 to 50; the
only missing combination of an ooze and a giant, Goo of Despair and Frostian, is used for it.
"""

import json
from pathlib import Path

import gamspy as gp

CARDS = json.loads((Path(__file__).parents[2] / "data" / "monster_cards.json").read_text())["monsters"]
DAYS = [
    {
        "day": ["5", "7", "12", "61", "32"],
        "night": [
            ("33", "51", 15),
            ("33", "40", 15),
            ("33", "36", 20),
            ("40", "51", 15),
            ("51", "36", 15),
            ("40", "36", 20),
        ],
    },
    {
        "day": ["25", "30", "37", "52", "39", "49", "23", "35", "53", "57"],
        "night": [
            ("56", "58", 15),
            ("56", "62", 15),
            ("31", "58", 20),
            ("31", "62", 15),
            ("9", "58", 15),
            ("9", "62", 20),
        ],
    },
]
LIFE = 20


def two_stage(day, night):
    m = gp.Container()
    i = gp.Set(m, "i", records=list(CARDS), description="monsters")
    s = gp.Set(m, "s", records=[f"night{k}" for k in range(1, len(night) + 1)], description="night encounters")
    known = gp.Set(m, "known", domain=i, records=day)
    shows = gp.Set(
        m, "shows", domain=[s, i], records=[(f"night{k}", a) for k, row in enumerate(night, 1) for a in row[:2]]
    )
    prob = gp.Parameter(m, "prob", domain=s, records=[(f"night{k}", row[2] / 100) for k, row in enumerate(night, 1)])
    life = gp.Parameter(m, "life", domain=i, records=[(key, card["life"]) for key, card in CARDS.items()])
    gold = gp.Parameter(m, "gold", domain=i, records=[(key, card["gold"]) for key, card in CARDS.items()])
    x = gp.Variable(m, "x", type="binary", domain=i, description="monster is defeated during the day")
    y = gp.Variable(m, "y", type="binary", domain=[s, i], description="monster is defeated at night")
    survive = gp.Equation(m, "survive", domain=s)
    survive[s] = gp.Sum(known, life[known] * x[known]) + gp.Sum(shows[s, i], life[i] * y[s, i]) <= LIFE
    expected = gp.Sum(known, gold[known] * x[known]) + gp.Sum(shows[s, i], prob[s] * gold[i] * y[s, i])
    model = gp.Model(m, "day", equations=[survive], problem="MIP", sense="max", objective=expected)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    first, second = (two_stage(day["day"], day["night"]) for day in DAYS)
    return {"objective": first + second, "day_1": first, "day_2": second}


if __name__ == "__main__":
    print(solve())
