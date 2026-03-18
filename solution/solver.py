import sys
import json
import math

PARAMS = ({'SOFT': -0.2761916616523142, 'MEDIUM': 0.010564591282628702, 'HARD': 0.23773264184030957}, {'SOFT': 0.053319245367302426, 'MEDIUM': -0.029148998954058983, 'HARD': 0.04162475276870702}, {'SOFT': 17, 'MEDIUM': 17, 'HARD': 19}, {'SOFT': 7, 'MEDIUM': 11, 'HARD': 14}, {'SOFT': 0.0013984525639027454, 'MEDIUM': 0.007325156377271466, 'HARD': 0.01124111767568759}, {'SOFT': 0.03609267626544975, 'MEDIUM': 0.03443723855377817, 'HARD': 0.024569821917053463})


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

def main():

    race = json.load(sys.stdin)

    order = simulate(race, PARAMS)

    print(json.dumps({
        "race_id": race["race_id"],
        "finishing_positions": order
    }))


if __name__ == "__main__":
    main()