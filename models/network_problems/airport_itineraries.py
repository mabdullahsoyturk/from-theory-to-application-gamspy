"""Fastest and cheapest itinerary from Venice to Los Angeles (Example 11.4 of the book, solved as shortest paths)."""

from _flow import minimum_cost_flow, path

# (from, to): flight time in hours, fare in euro (Figure 11.10)
FLIGHTS = {
    ("VCE", "MXP"): (1.0, 150),
    ("VCE", "AMS"): (1.5, 140),
    ("VCE", "FRA"): (1.4, 170),
    ("MXP", "AMS"): (1.0, 90),
    ("MXP", "FRA"): (1.3, 150),
    ("MXP", "BOS"): (7.0, 700),
    ("MXP", "JFK"): (8.2, 810),
    ("AMS", "JFK"): (8.0, 500),
    ("FRA", "AMS"): (1.0, 85),
    ("FRA", "JFK"): (8.4, 890),
    ("FRA", "ORD"): (8.5, 750),
    ("BOS", "JFK"): (1.3, 230),
    ("BOS", "LAX"): (6.0, 450),
    ("JFK", "LAX"): (6.2, 480),
    ("ORD", "BOS"): (1.8, 310),
    ("ORD", "JFK"): (2.3, 250),
    ("ORD", "LAX"): (5.8, 630),
}


def solve():
    airports = dict.fromkeys([a for flight in FLIGHTS for a in flight], 0)
    airports.update(VCE=1, LAX=-1)
    time, fastest = minimum_cost_flow({key: (v[0], None) for key, v in FLIGHTS.items()}, airports, binary=True)
    fare, cheapest = minimum_cost_flow({key: (v[1], None) for key, v in FLIGHTS.items()}, airports, binary=True)
    return {
        "objective": time,
        "fastest": path(fastest, "VCE"),
        "fare": fare,
        "cheapest": path(cheapest, "VCE"),
    }


if __name__ == "__main__":
    print(solve())
