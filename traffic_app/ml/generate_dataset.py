"""
Generates a realistic traffic dataset with city zones/nodes.
Each record: date, day_of_month, hour, day_of_week, month,
             weather, holiday, weekend, zone_id, traffic_volume,
             incident, road_type
"""
import pandas as pd
import numpy as np
from pathlib import Path

# ── Toshkent shahrining asosiy yo'l tugumlari ─────────────────────────────────
CITY_ZONES = [
    {'id': 1,  'name': 'Chilonzor',     'lat': 41.2995, 'lon': 69.2401, 'road_type': 'arterial',  'base_mult': 1.10},
    {'id': 2,  'name': 'Yunusobod',     'lat': 41.3411, 'lon': 69.3072, 'road_type': 'arterial',  'base_mult': 1.05},
    {'id': 3,  'name': 'Mirzo Ulugbek', 'lat': 41.3213, 'lon': 69.3460, 'road_type': 'highway',   'base_mult': 1.25},
    {'id': 4,  'name': 'Shayxontohur', 'lat': 41.3167, 'lon': 69.2500, 'road_type': 'arterial',  'base_mult': 1.00},
    {'id': 5,  'name': 'Olmazor',       'lat': 41.3300, 'lon': 69.2150, 'road_type': 'local',     'base_mult': 0.80},
    {'id': 6,  'name': 'Sergeli',       'lat': 41.2450, 'lon': 69.2700, 'road_type': 'local',     'base_mult': 0.75},
    {'id': 7,  'name': 'Bektemir',      'lat': 41.2780, 'lon': 69.3800, 'road_type': 'local',     'base_mult': 0.70},
    {'id': 8,  'name': 'Yashnobod',     'lat': 41.2900, 'lon': 69.3200, 'road_type': 'arterial',  'base_mult': 0.90},
    {'id': 9,  'name': 'Yakkasaroy',    'lat': 41.3050, 'lon': 69.2780, 'road_type': 'arterial',  'base_mult': 1.00},
    {'id': 10, 'name': 'Markaz',        'lat': 41.2995, 'lon': 69.2401, 'road_type': 'highway',   'base_mult': 1.40},
]

ROAD_TYPE_MULT = {'highway': 1.5, 'arterial': 1.0, 'local': 0.6}

WEATHER_CONDITIONS = ['Clear', 'Cloudy', 'Rainy', 'Foggy', 'Snowy']
WEATHER_WEIGHTS    = [0.45,    0.25,    0.18,    0.08,    0.04]
WEATHER_IMPACT     = {'Clear': 1.00, 'Cloudy': 0.95, 'Rainy': 0.78, 'Foggy': 0.68, 'Snowy': 0.48}

UZ_HOLIDAYS = {
    (1,1),(3,8),(3,21),(5,9),(9,1),(10,1),(12,8),
}


def generate_traffic_dataset(output_path: Path, n_days: int = 365) -> pd.DataFrame:
    np.random.seed(42)
    records = []
    base_date = pd.Timestamp('2023-01-01')

    for day_offset in range(n_days):
        date      = base_date + pd.Timedelta(days=day_offset)
        dow       = date.dayofweek
        is_weekend = int(dow >= 5)
        is_holiday = int((date.month, date.day) in UZ_HOLIDAYS)
        weather    = np.random.choice(WEATHER_CONDITIONS, p=WEATHER_WEIGHTS)
        w_factor   = WEATHER_IMPACT[weather]
        incident   = int(np.random.random() < 0.04)   # 4% ehtimol

        for hour in range(24):
            # soatlik bazaviy hajm
            if   7 <= hour <= 9:   base = np.random.randint(1800, 2800)
            elif 16 <= hour <= 18: base = np.random.randint(2000, 3000)
            elif 11 <= hour <= 13: base = np.random.randint(1200, 1800)
            elif 22 <= hour or hour <= 5: base = np.random.randint(80, 450)
            else:                  base = np.random.randint(700, 1400)

            if is_weekend: base = int(base * np.random.uniform(0.55, 0.75))
            if is_holiday: base = int(base * np.random.uniform(0.38, 0.60))

            seasonal = 1.0 + 0.10 * np.sin((date.month - 3) * np.pi / 6)
            base = int(base * seasonal * w_factor)
            if incident: base = int(base * 0.60)

            for zone in CITY_ZONES:
                z_base = int(base * zone['base_mult'] * ROAD_TYPE_MULT[zone['road_type']])
                noise  = int(np.random.normal(0, z_base * 0.09))
                volume = max(0, z_base + noise)

                records.append({
                    'date':              date.strftime('%Y-%m-%d'),
                    'day_of_month':      date.day,
                    'hour':              hour,
                    'day_of_week':       dow,
                    'month':             date.month,
                    'weather_condition': weather,
                    'is_holiday':        is_holiday,
                    'is_weekend':        is_weekend,
                    'incident':          incident,
                    'zone_id':           zone['id'],
                    'road_type':         zone['road_type'],
                    'traffic_volume':    volume,
                })

    df = pd.DataFrame(records)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[Dataset] {len(df):,} qator saqlandi → {output_path}")
    return df


if __name__ == '__main__':
    here = Path(__file__).parent
    generate_traffic_dataset(here / 'dataset' / 'traffic_data.csv')
