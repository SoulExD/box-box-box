import sys
import json
import numpy as np

# Injecting your newly optimized parameters
B = {'SOFT': -1.377, 'MEDIUM': 0.027, 'HARD': 1.201}
L = {'SOFT': 6.1, 'MEDIUM': 28.8, 'HARD': 78.3}
G = 3.4711
Tg = 0.00889
Q = 0.07873
T = 0.03032

def solve():
    # 1. Read input from stdin
    input_data = sys.stdin.read()
    if not input_data.strip():
        return
        
    race = json.loads(input_data)
    
    config = race['race_config']
    base_time = config['base_lap_time']
    track_temp = config['track_temp']
    pit_penalty = config['pit_lane_time']
    total_laps = config['total_laps']
    
    driver_times = {}
    
    # 2. Simulate the race lap-by-lap
    for pos, strategy in race['strategies'].items():
        driver_id = strategy['driver_id']
        current_tire = strategy['starting_tire']
        
        # O(1) lookup map for pit stops
        pit_stops = {stop['lap']: stop['to_tire'] for stop in strategy['pit_stops']}
        
        total_time = 0.0
        tire_age = 0
        
        for lap in range(1, total_laps + 1):
            tire_age += 1 
            
            b_val = B[current_tire]
            l_val = L[current_tire]
            
            # Apply your mathematical model
            grace = G * np.sqrt(l_val)
            g_eff = grace / (1 + Tg * track_temp)
            deg = max(0, tire_age - g_eff)
            wear = (Q * (deg ** 3) / l_val) * (1 + T * track_temp)
            
            lap_time = base_time + b_val + wear
            total_time += lap_time
            
            # Process pit stops
            if lap in pit_stops:
                total_time += pit_penalty
                current_tire = pit_stops[lap]
                tire_age = 0
                
        driver_times[driver_id] = total_time
        
    # 3. Sort drivers by fastest time
    ranked_drivers = sorted(driver_times.keys(), key=lambda d: driver_times[d])
    
    # 4. Output the result to stdout
    output = {
        "race_id": race["race_id"],
        "finishing_positions": ranked_drivers
    }
    
    print(json.dumps(output))

if __name__ == "__main__":
    solve()