from collections import defaultdict, deque

import numpy as np

from preprocess import history_df

# Define the features for the model
FEATURES = [
    'driver_finish_5',
    'driver_points_5',
    'driver_win_rate_5',
    'driver_podium_rate_5',
    'team_points_5',
    'team_win_rate_5',
    'circuit_finish_3',
    'circuit_win_rate_3',
    'driver_history_count'
]

# Define dictionaries to store recent history for drivers, teams, and circuits. defaultdict automatically creates a value for a new key, which in this case is a deque holding maximum 5 historical items
driver_history = defaultdict(lambda: deque(maxlen=5))
teams_history = defaultdict(lambda: deque(maxlen=5))
circuit_history = defaultdict(lambda: deque(maxlen=5))

# input args: some historical record (in this case the defaultdict containing the deques), a specific field across which an arithmetic mean will be calculated
def average(records, column):
    return float(np.mean([row[column] for row in records])) if records else np.nan # calculate an average across a defined column, if no data is available, return a NaN value

def features(driver, team, circuit):
    d, t, c = driver_history[driver], teams_history[team], circuit_history[(driver, circuit)]

    return dict(zip(FEATURES,
                [average(d, 'finish'),
                 average(d, 'points'),
                 average(d, 'win'),
                 average(d, 'podium'),
                 average(t, 'points'),
                 average(t, 'win'),
                 average(c, 'finish'),
                 average(c, 'win'),
                 len(d)
                 ]))

rows = []

for (season, round), race in history_df.groupby(['season', 'round'], sort=True):

    for _, r in race.iterrows():
        rows.append({**features(r.driverId, r.constructorId, r.circuitId), 
                    'season' : int(season),
                    'round' : int(round),
                    'race_id' : f'{season} - {round}',
                    'raceName' : r.raceName,
                    'circuitId' : r.circuitId,
                    'driverId' : r.driverId,
                    'driver' : f'{r.giverName} {r.familyName}',
                    'won' : int(r.position == 1)
                    })