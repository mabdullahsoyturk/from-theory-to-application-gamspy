"""Which books to pack: one bag, or two bags that may not mix genres (Examples 4.2 and 4.3 of the book)."""

import gamspy as gp

WEIGHT = {"1": 1.1, "2": 0.8, "3": 0.6, "4": 0.9, "5": 1.0, "6": 1.2}
RATING = {"1": 4.8, "2": 4.6, "3": 4.9, "4": 4.2, "5": 4.7, "6": 4.8}
SCIENCE_FICTION, MYSTERY = ["1", "3", "5"], ["2", "4", "6"]


def pack(bags, separate_genres):
    m = gp.Container()
    i = gp.Set(m, "i", records=list(WEIGHT), description="books")
    b = gp.Set(m, "b", records=list(bags), description="bags")
    clash = gp.Set(m, "clash", domain=[i, i], description="pairs of books that may not share a bag")
    if separate_genres:
        clash.setRecords([(s, t) for s in SCIENCE_FICTION for t in MYSTERY])
    j = gp.Alias(m, "j", i)
    weight = gp.Parameter(m, "weight", domain=i, records=list(WEIGHT.items()))
    rating = gp.Parameter(m, "rating", domain=i, records=list(RATING.items()))
    capacity = gp.Parameter(m, "capacity", domain=b, records=list(bags.items()))
    x = gp.Variable(m, "x", type="binary", domain=[i, b], description="book i goes into bag b")

    once = gp.Equation(m, "once", domain=i)
    once[i] = gp.Sum(b, x[i, b]) <= 1
    fits = gp.Equation(m, "fits", domain=b)
    fits[b] = gp.Sum(i, weight[i] * x[i, b]) <= capacity[b]
    genre = gp.Equation(m, "genre", domain=[i, j, b])
    genre[i, j, b].where[clash[i, j]] = x[i, b] + x[j, b] <= 1

    model = gp.Model(
        m,
        "books",
        equations=[once, fits, genre] if separate_genres else [once, fits],
        problem="MIP",
        sense="max",
        objective=gp.Sum([i, b], rating[i] * x[i, b]),
    )
    model.solve(options=gp.Options(relative_optimality_gap=0))
    assert model.status == gp.ModelStatus.OptimalGlobal
    return model.objective_value


def solve():
    one_bag = pack({"bag": 3}, separate_genres=False)
    two_bags = pack({"bag1": 2.2, "bag2": 2.3}, separate_genres=True)
    return {"objective": one_bag, "two_bags": two_bags}


if __name__ == "__main__":
    print(solve())
