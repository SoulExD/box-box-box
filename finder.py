import json
import numpy as np
import os
from glob import glob
from scipy.optimize import differential_evolution


DATA_DIR = "data/historical_races"


# =============================
# 1. Load ALL races (30000)
# =============================

def load_races(max_races=None):

    races = []

    files = sorted(glob(os.path.join(DATA_DIR, "*.json")))

    for f in files:

        with open(f, "r") as fp:

            data = json.load(fp)

            if isinstance(data, list):
                races.extend(data)
            else:
                races.extend(list(data.values()))

    if max_races is not None:
        races = races[:max_races]

    print("Loaded races:", len(races))

    return races


# =============================
# 2. Simulation
# =============================

def simulate_race(race, params):

    B = {'SOFT': params[0], 'MEDIUM': params[1], 'HARD': params[2]}
    L = {'SOFT': params[3], 'MEDIUM': params[4], 'HARD': params[5]}

    G, Tg, Q, T = params[6], params[7], params[8], params[9]

    config = race['race_config']

    base_time = config['base_lap_time']
    track_temp = config['track_temp']
    pit_penalty = config['pit_lane_time']
    total_laps = config['total_laps']

    driver_times = {}

    for pos, strategy in race['strategies'].items():

        driver_id = strategy['driver_id']
        current_tire = strategy['starting_tire']

        pit_stops = {s['lap']: s['to_tire'] for s in strategy['pit_stops']}

        total_time = 0.0
        tire_age = 0

        for lap in range(1, total_laps + 1):

            tire_age += 1

            b_val = B[current_tire]
            l_val = L[current_tire]

            grace = G * np.sqrt(l_val)

            g_eff = grace / (1 + Tg * track_temp)

            deg = max(0, tire_age - g_eff)

            wear = (Q * (deg ** 3) / l_val) * (1 + T * track_temp)

            lap_time = base_time + b_val + wear

            total_time += lap_time

            if lap in pit_stops:

                total_time += pit_penalty
                current_tire = pit_stops[lap]
                tire_age = 0

        driver_times[driver_id] = total_time

    ranked = sorted(driver_times.keys(), key=lambda d: driver_times[d])

    return ranked


# =============================
# 3. Cost function
# =============================

def cost_function(params, races):

    total_error = 0

    for race in races:

        sim_rank = simulate_race(race, params)
        real_rank = race['finishing_positions']

        for pos, driver in enumerate(real_rank):

            sim_pos = sim_rank.index(driver)

            total_error += (pos - sim_pos) ** 2

    return total_error / len(races)


# =============================
# 4. MAIN
# =============================

if __name__ == "__main__":

    # ⚠️ start smaller first (30k is slow)
    races = load_races(max_races=3000)

    bounds = [

        (-3, 3),  # B soft
        (-3, 3),  # B med
        (-3, 3),  # B hard

        (5, 40),   # L soft
        (10, 60),  # L med
        (20, 80),  # L hard

        (0.1, 5),     # G
        (0.001, 0.1), # Tg
        (0.001, 1),   # Q
        (0.001, 0.1), # T
    ]

    print("Starting optimization...")

    result = differential_evolution(

        cost_function,
        bounds,
        args=(races,),
        maxiter=100,
        popsize=15,
        disp=True,
    )

    print("\nDone")
    print(result)