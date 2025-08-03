# src/data_generator.py

import pandas as pd
import numpy as np
import os

# Define a list of major global ports and cities with their coordinates
LOCATIONS = {
    'New York': (40.7128, -74.0060),
    'Los Angeles': (34.0522, -118.2437),
    'Chicago': (41.8781, -87.6298),
    'Houston': (29.7604, -95.3698),
    'Shanghai': (31.2304, 121.4737),
    'Singapore': (1.3521, 103.8198),
    'Rotterdam': (51.9244, 4.4777),
    'Hamburg': (53.5511, 9.9937),
    'Dubai': (25.276987, 55.296249),
    'Santos': (-23.9608, -46.3331), # Brazil
    'London': (51.5072, -0.1276)
}

# Configuration
NUM_ROWS = 1000
CARRIERS = ['MSC', 'COSCO', 'CMA', 'YANG']
STATUSES = ['Delivered', 'In Transit', 'Out for Delivery', 'Delayed']

# --- Generate Base Data ---
location_names = list(LOCATIONS.keys())
origins = np.random.choice(location_names, NUM_ROWS)
destinations = [np.random.choice([loc for loc in location_names if loc != o]) for o in origins]

df = pd.DataFrame({
    'OrderID': [f"ORD{1000 + i}" for i in range(NUM_ROWS)],
    'Carrier': np.random.choice(CARRIERS, NUM_ROWS),
    'Status': np.random.choice(STATUSES, NUM_ROWS),
    'Origin': origins,
    'Destination': destinations,
    'Weight_kg': np.random.uniform(10, 500, NUM_ROWS).round(2),
    'TotalCost': np.random.uniform(100, 2000, NUM_ROWS).round(2),
    'OriginLat': [LOCATIONS[o][0] for o in origins],
    'OriginLon': [LOCATIONS[o][1] for o in origins],
    'DestLat': [LOCATIONS[d][0] for d in destinations],
    'DestLon': [LOCATIONS[d][1] for d in destinations],
})

# --- Generate ShipDate, DeliveryDate, and OnTime status ---
# Create ShipDate
df['ShipDate'] = pd.to_datetime(pd.to_datetime('2025-01-01') + pd.to_timedelta(np.random.randint(0, 364, NUM_ROWS), 'd'))

# Create DeliveryDate by adding a random duration
delivery_duration = pd.to_timedelta(np.random.randint(3, 15, NUM_ROWS), 'd')
df['DeliveryDate'] = df['ShipDate'] + delivery_duration

# Create OnTime status
# We'll consider anything <= 10 days as on-time for this example
df['OnTime'] = (df['DeliveryDate'] - df['ShipDate']).dt.days <= 10

# For delayed shipments, OnTime must be False
df.loc[df['Status'] == 'Delayed', 'OnTime'] = False

# For non-delivered shipments, OnTime is not applicable (set to None/null) and DeliveryDate is blank
df.loc[df['Status'] != 'Delivered', 'DeliveryDate'] = pd.NaT
df.loc[df['Status'] != 'Delivered', 'OnTime'] = None

# --- Save to CSV ---
# Make sure the 'data' directory exists
if not os.path.exists('data'):
    os.makedirs('data')

df.to_csv('data/logistics_data.csv', index=False, date_format='%Y-%m-%d')
print(f"Successfully generated new 'logistics_data.csv' with {NUM_ROWS} international shipments.")
