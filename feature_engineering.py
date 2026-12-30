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
                [average(d, 'finish'), # calculate the average finish position in the last 5 races for this driver by passing the deque 'd' and the 'finish' column to the mean calculating function
                 average(d, 'points'),
                 average(d, 'win'),
                 average(d, 'podium'),
                 average(t, 'points'),
                 average(t, 'win'),
                 average(c, 'finish'),
                 average(c, 'win'),
                 len(d)
                 ]))

rows = [] # define a list to store feature dictionaries per driver, team, and circuit combination for each race in the historical dataset

print(f'Columns in history_df: {history_df.columns.tolist()}')

# loop through the historical dataset groups (race_df dataframes which are the output of the groupby object) sorted by season and round
for (season, round), race_df in history_df.groupby(['season', 'round'], sort=True): # sort=True specifies that the groups (values / race_dfs) should be sorted in the order of the keys (first by season and rthen by round)

    for _, r in race_df.iterrows(): # ignore the unpacked row index value _
        rows.append({**features(r.driverId, r.constructorId, r.circuitId), 
                    'season' : int(season),
                    'round' : int(round),
                    'race_id' : f'{season} - {round}',
                    'raceName' : r.raceName,
                    'circuitId' : r.circuitId,
                    'driverId' : r.driverId,
                    'driver' : f'{r.givenName} {r.familyName}',
                    'won' : int(r.position == 1)
                    })