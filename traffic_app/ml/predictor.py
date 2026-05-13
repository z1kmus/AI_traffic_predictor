"""
Predictor: bitta zona uchun va barcha zonalar uchun bashorat.
"""
import json, pickle
from pathlib import Path
import numpy as np

CITY_ZONES = [
    {'id':1,  'name':'Chilonzor',     'lat':41.2995,'lon':69.2401,'road_type':'arterial'},
    {'id':2,  'name':'Yunusobod',     'lat':41.3411,'lon':69.3072,'road_type':'arterial'},
    {'id':3,  'name':'Mirzo Ulugbek', 'lat':41.3213,'lon':69.3460,'road_type':'highway'},
    {'id':4,  'name':'Shayxontohur', 'lat':41.3167,'lon':69.2500,'road_type':'arterial'},
    {'id':5,  'name':'Olmazor',       'lat':41.3300,'lon':69.2150,'road_type':'local'},
    {'id':6,  'name':'Sergeli',       'lat':41.2450,'lon':69.2700,'road_type':'local'},
    {'id':7,  'name':'Bektemir',      'lat':41.2780,'lon':69.3800,'road_type':'local'},
    {'id':8,  'name':'Yashnobod',     'lat':41.2900,'lon':69.3200,'road_type':'arterial'},
    {'id':9,  'name':'Yakkasaroy',    'lat':41.3050,'lon':69.2780,'road_type':'arterial'},
    {'id':10, 'name':'Markaz',        'lat':41.2995,'lon':69.2401,'road_type':'highway'},
]

def volume_to_level(v):
    if v < 500:   return 'Juda past',  '#22d3ee'
    if v < 1000:  return 'Past',       '#34d399'
    if v < 1600:  return "O'rtacha",   '#fbbf24'
    if v < 2200:  return 'Yuqori',     '#f97316'
    if v < 3000:  return 'Juda yuqori','#ef4444'
    return 'Kritik', '#dc2626'

def _load(model_path, scaler_path):
    if not model_path.exists():
        raise RuntimeError("Model o'rgatilmagan. Avval train qiling.")
    with open(model_path,'rb')  as f: model  = pickle.load(f)
    with open(scaler_path,'rb') as f: scaler = pickle.load(f)
    meta_path = model_path.parent / 'model_meta.json'
    with open(meta_path) as f: meta = json.load(f)
    return model, scaler, meta

def _get_paths():
    try:
        from django.conf import settings
        return Path(settings.MODEL_PATH), Path(settings.SCALER_PATH)
    except Exception:
        here = Path(__file__).parent
        return here/'model'/'traffic_model.pkl', here/'model'/'scaler.pkl'

def predict_traffic(hour, day_of_month, day_of_week, month,
                    weather, is_holiday, is_weekend, incident=0, zone_id=10):
    mp, sp = _get_paths()
    model, scaler, meta = _load(mp, sp)

    w_map  = {c:i for i,c in enumerate(sorted(meta['weather_classes']))}
    rt_map = {c:i for i,c in enumerate(sorted(meta['road_type_classes']))}

    zone = next((z for z in CITY_ZONES if z['id'] == zone_id), CITY_ZONES[0])
    rt_enc = rt_map.get(zone['road_type'], 0)
    w_enc  = w_map.get(weather, 0)

    feat = np.array([[hour, day_of_month, day_of_week, month,
                      w_enc, is_holiday, is_weekend, incident,
                      zone_id, rt_enc]], dtype=float)
    vol  = int(max(0, round(model.predict(scaler.transform(feat))[0])))
    level, color = volume_to_level(vol)
    return {'volume': vol, 'level': level, 'color': color,
            'zone_name': zone['name'], 'zone_id': zone_id}


def predict_all_zones(hour, day_of_month, day_of_week, month,
                      weather, is_holiday, is_weekend, incident=0):
    """Barcha 10 zona uchun bashorat qaytaradi."""
    mp, sp = _get_paths()
    model, scaler, meta = _load(mp, sp)

    w_map  = {c:i for i,c in enumerate(sorted(meta['weather_classes']))}
    rt_map = {c:i for i,c in enumerate(sorted(meta['road_type_classes']))}
    w_enc  = w_map.get(weather, 0)

    results = []
    for zone in CITY_ZONES:
        rt_enc = rt_map.get(zone['road_type'], 0)
        feat   = np.array([[hour, day_of_month, day_of_week, month,
                            w_enc, is_holiday, is_weekend, incident,
                            zone['id'], rt_enc]], dtype=float)
        vol    = int(max(0, round(model.predict(scaler.transform(feat))[0])))
        level, color = volume_to_level(vol)
        results.append({
            'zone_id':   zone['id'],
            'zone_name': zone['name'],
            'lat':       zone['lat'],
            'lon':       zone['lon'],
            'road_type': zone['road_type'],
            'volume':    vol,
            'level':     level,
            'color':     color,
        })
    return results
