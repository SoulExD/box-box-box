import random
import math
import json
import os
from glob import glob


DATA_DIR = "data/historical_races"


# =========================
# LOAD RACES
# =========================

def load_races():

    races = []

    files = sorted(glob(os.path.join(DATA_DIR, "*.json")))

    for f in files:

        with open(f) as fp:
            data = json.load(fp)
            races.extend(data)

    print("Loaded races:", len(races))

    return races


# =========================
# SOLVER (BEST MODEL)
# =========================

def simulate(race, p):

    B, Q, L, G, T, Tg = p

    cfg = race["race_config"]
    strategies = race["strategies"]

    base = cfg["base_lap_time"]
    pit = cfg["pit_lane_time"]
    temp = cfg["track_temp"]
    laps = cfg["total_laps"]

    drivers = {}

    for pos, s in strategies.items():

        drivers[s["driver_id"]] = {
            "tire": s["starting_tire"],
            "age": 0,
            "time": 0.0,
            "stops": {x["lap"]: x for x in s["pit_stops"]},
        }

    for lap in range(1, laps + 1):

        for d in drivers.values():

            tire = d["tire"]

            d["age"] += 1

            # BEST KNOWN MODEL
            grace = G[tire] * math.sqrt(L[tire])

            G_eff = grace / (1 + Tg[tire] * temp)

            deg = d["age"] - G_eff

            if deg < 0:
                deg = 0

            wear = Q[tire] * (deg ** 3) / max(1, L[tire])

            wear *= (1 + T[tire] * temp)

            lap_time = base + B[tire] + wear

            d["time"] += lap_time

            if lap in d["stops"]:

                stop = d["stops"][lap]

                d["time"] += pit
                d["tire"] = stop["to_tire"]
                d["age"] = 0

    result = sorted(
        drivers.items(),
        key=lambda x: x[1]["time"]
    )

    return [x[0] for x in result]


# =========================
# SCORE (FIXED)
# =========================

def score(p, races):

    errors = 0

    for r in races:

        pred = simulate(r, p)

        if pred != r["finishing_positions"]:
            errors += 1

    return errors


# =========================
# RANDOM PARAMS
# =========================

def random_params():

    B = {
        "SOFT": random.uniform(-0.4, -0.1),
        "MEDIUM": 0,
        "HARD": random.uniform(0.1, 0.4),
    }

    Q = {
        "SOFT": random.uniform(0.02, 0.06),
        "MEDIUM": random.uniform(0.005, 0.03),
        "HARD": random.uniform(0.005, 0.02),
    }

    L = {
        "SOFT": random.randint(5, 15),
        "MEDIUM": random.randint(8, 20),
        "HARD": random.randint(15, 40),
    }

    G = {
        "SOFT": random.randint(2, 8),
        "MEDIUM": random.randint(4, 12),
        "HARD": random.randint(6, 15),
    }

    T = {
        "SOFT": random.uniform(0, 0.02),
        "MEDIUM": random.uniform(0, 0.02),
        "HARD": random.uniform(0, 0.02),
    }

    Tg = {
        "SOFT": random.uniform(0, 0.05),
        "MEDIUM": random.uniform(0, 0.05),
        "HARD": random.uniform(0, 0.05),
    }

    return (B, Q, L, G, T, Tg)


# =========================
# MUTATE
# =========================

def mutate(p, strength=1.0):

    B, Q, L, G, T, Tg = p

    B = B.copy()
    Q = Q.copy()
    L = L.copy()
    G = G.copy()
    T = T.copy()
    Tg = Tg.copy()

    for t in B:
        if t != "MEDIUM":
            B[t] += random.uniform(-0.01, 0.01) * strength

    for t in Q:
        Q[t] += random.uniform(-0.002, 0.002) * strength

    for t in L:
        L[t] = max(1, L[t] + random.choice([-1, 0, 1]))

    for t in G:
        G[t] = max(0, G[t] + random.choice([-1, 0, 1]))

    for t in T:
        T[t] += random.uniform(-0.002, 0.002) * strength

    for t in Tg:
        Tg[t] += random.uniform(-0.002, 0.002) * strength

    return (B, Q, L, G, T, Tg)


# =========================
# FIND
# =========================

def find():

    races = load_races()

    best = random_params()
    best_score = score(best, races)

    print("START:", best_score)

    stuck = 0

    for i in range(1000000):

        if stuck > 5000:
            p = random_params()
            stuck = 0
        else:
            p = mutate(best, strength=1 if stuck < 1000 else 2)

        s = score(p, races)

        if s < best_score:

            best_score = s
            best = p
            stuck = 0

            print("\nNEW BEST:", best_score)
            print(best)

        else:
            stuck += 1


if __name__ == "__main__":
    find()