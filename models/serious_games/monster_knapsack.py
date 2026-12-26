"""The three levels of the knapsack card game (Serious games/Knapsack Problem (KP)/Knapsack Problem.pdf).

Level 1 is a 0-1 knapsack over ten monsters. From level 2 on only one monster of each type may be defeated unless a
weapon against that type is bought (10 gold). In level 3 one armor (30 gold) halves the damage of one type. One life
point must remain in each level. The game draws the monsters of levels 2 and 3 at random; one draw each (seed 0 of
Python's random module) is stored in data/monster_cards.json together with the values on the cards.
"""

import json
from pathlib import Path

import gamspy as gp

CARDS = json.loads((Path(__file__).parents[2] / "data" / "monster_cards.json").read_text())
WEAPONS = ["Humanoid", "Ooze", "Beast", "Undead", "Giant"]
ARMOR = ["Fey", "Dragon", "Fiend"]


def play(cards, life_points, limit_types, armor):
    m = gp.Container()
    monsters = {key: CARDS["monsters"][key] for key in cards}
    i = gp.Set(m, "i", records=list(monsters), description="monsters")
    k = gp.Set(m, "k", records=WEAPONS + ARMOR, description="types")
    of = gp.Set(m, "of", domain=[i, k], records=[(key, v["type"]) for key, v in monsters.items()])
    weapon = gp.Set(m, "weapon", domain=k, records=WEAPONS)
    protection = gp.Set(m, "protection", domain=k, records=ARMOR)
    damage = gp.Parameter(m, "damage", domain=i, records=[(key, v["life"]) for key, v in monsters.items()])
    gold = gp.Parameter(m, "gold", domain=i, records=[(key, v["gold"]) for key, v in monsters.items()])

    x = gp.Variable(m, "x", type="binary", domain=i, description="monster is defeated")
    h = gp.Variable(m, "h", type="binary", domain=i, description="monster is defeated with half the damage")
    w = gp.Variable(m, "w", type="binary", domain=k, description="weapon is bought")
    a = gp.Variable(m, "a", type="binary", domain=k, description="armor is bought")

    survive = gp.Equation(m, "survive")
    survive[...] = gp.Sum(i, damage[i] * (x[i] - 0.5 * h[i])) <= life_points - 1
    equations = [survive]
    profit = gp.Sum(i, gold[i] * x[i])
    if limit_types:
        one_each = gp.Equation(m, "one_each", domain=k)
        one_each[k] = gp.Sum(of[i, k], x[i]) <= 1 + (gp.Card(i) - 1) * w[k].where[weapon[k]]
        equations.append(one_each)
        profit = profit - 10 * gp.Sum(weapon, w[weapon])
    if armor:
        defeated = gp.Equation(m, "defeated", domain=i)
        defeated[i] = h[i] <= x[i]
        worn = gp.Equation(m, "worn", domain=[i, k])
        worn[of[i, k]] = h[i] <= a[k].where[protection[k]]
        one_armor = gp.Equation(m, "one_armor")
        one_armor[...] = gp.Sum(protection, a[protection]) <= 1
        equations += [defeated, worn, one_armor]
        profit = profit - 30 * gp.Sum(protection, a[protection])
    else:
        h.fx[i] = 0
    model = gp.Model(m, "game", equations=equations, problem="MIP", sense="max", objective=profit)
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    level_1 = [key for key, card in CARDS["monsters"].items() if card["level"] == 1]
    return {
        "objective": play(level_1, 16, limit_types=False, armor=False),
        "level_2": play(CARDS["level_2"], 26, limit_types=True, armor=False),
        "level_3": play(CARDS["level_3"], 51, limit_types=True, armor=True),
    }


if __name__ == "__main__":
    print(solve())
