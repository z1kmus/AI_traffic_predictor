"""
Linear Regression + zone-aware training.
Features: hour, day_of_month, day_of_week, month,
          weather_encoded, is_holiday, is_weekend, incident,
          zone_id, road_type_encoded
"""
import pickle, json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from .generate_dataset import generate_traffic_dataset, CITY_ZONES

STYLE = {
    'bg': '#0f172a', 'panel': '#1e293b', 'accent': '#38bdf8',
    'accent2': '#818cf8', 'green': '#34d399', 'orange': '#fb923c',
    'text': '#e2e8f0', 'grid': '#334155',
}

def _get_paths():
    try:
        from django.conf import settings
        return (Path(settings.DATASET_PATH), Path(settings.MODEL_PATH),
                Path(settings.SCALER_PATH), Path(settings.GRAPHS_DIR))
    except Exception:
        here = Path(__file__).parent
        return (here/'dataset'/'traffic_data.csv', here/'model'/'traffic_model.pkl',
                here/'model'/'scaler.pkl', here/'graphs')

def _apply_dark(fig, axes):
    fig.patch.set_facecolor(STYLE['bg'])
    for ax in (axes if hasattr(axes, '__iter__') else [axes]):
        ax.set_facecolor(STYLE['panel'])
        ax.tick_params(colors=STYLE['text'], labelsize=8)
        ax.xaxis.label.set_color(STYLE['text'])
        ax.yaxis.label.set_color(STYLE['text'])
        ax.title.set_color(STYLE['text'])
        for spine in ax.spines.values(): spine.set_edgecolor(STYLE['grid'])
        ax.grid(color=STYLE['grid'], linestyle='--', linewidth=0.4, alpha=0.6)

def preprocess(df: pd.DataFrame):
    df = df.copy()
    df.drop(columns=['date'], errors='ignore', inplace=True)
    le_weather   = LabelEncoder()
    le_road      = LabelEncoder()
    df['weather_encoded']   = le_weather.fit_transform(df['weather_condition'])
    df['road_type_encoded'] = le_road.fit_transform(df['road_type'])
    df.drop(columns=['weather_condition', 'road_type'], inplace=True)
    df.fillna(df.median(numeric_only=True), inplace=True)

    feature_cols = ['hour', 'day_of_month', 'day_of_week', 'month',
                    'weather_encoded', 'is_holiday', 'is_weekend',
                    'incident', 'zone_id', 'road_type_encoded']
    X = df[feature_cols].values
    y = df['traffic_volume'].values
    return X, y, le_weather, le_road, feature_cols

# ── Grafiklar ─────────────────────────────────────────────────────────────────
def graph_actual_vs_predicted(y_test, y_pred, graphs_dir):
    fig, ax = plt.subplots(figsize=(11, 4))
    idx = np.arange(len(y_test)); rng = np.random.default_rng(0)
    sel = np.sort(rng.choice(idx, min(300, len(idx)), replace=False))
    ax.plot(sel, y_test[sel], color=STYLE['accent'],  lw=1.2, label='Haqiqiy', alpha=0.9)
    ax.plot(sel, y_pred[sel], color=STYLE['accent2'], lw=1.2, label='Bashorat', alpha=0.9, linestyle='--')
    ax.set_title('Haqiqiy va Bashorat qilingan Trafik Hajmi'); ax.set_xlabel('Namuna'); ax.set_ylabel('Hajm')
    ax.legend(facecolor=STYLE['panel'], labelcolor=STYLE['text'])
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'actual_vs_predicted.png', dpi=150); plt.close(fig)

def graph_traffic_trends(df, graphs_dir):
    hourly = df.groupby('hour')['traffic_volume'].mean()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.fill_between(hourly.index, hourly.values, alpha=0.2, color=STYLE['accent'])
    ax.plot(hourly.index, hourly.values, color=STYLE['accent'], lw=2, marker='o', ms=3)
    ax.set_title('Soat bo\'yicha O\'rtacha Trafik'); ax.set_xlabel('Soat'); ax.set_ylabel('O\'rtacha Hajm')
    ax.set_xticks(range(0,24,2))
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'traffic_trends.png', dpi=150); plt.close(fig)

def graph_regression_scatter(y_test, y_pred, graphs_dir):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_test, y_pred, alpha=0.15, s=5, color=STYLE['accent'], edgecolors='none')
    mn, mx = min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())
    ax.plot([mn,mx],[mn,mx], color='#f87171', lw=1.5, linestyle='--', label='Ideal')
    ax.set_title('Regression Scatter'); ax.set_xlabel('Haqiqiy'); ax.set_ylabel('Bashorat')
    ax.legend(facecolor=STYLE['panel'], labelcolor=STYLE['text'])
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'regression_scatter.png', dpi=150); plt.close(fig)

def graph_weekly_pattern(df, graphs_dir):
    day_names = ['Du','Se','Ch','Pa','Ju','Sh','Ya']
    weekly = df.groupby('day_of_week')['traffic_volume'].mean()
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = [STYLE['accent2'] if i >= 5 else STYLE['accent'] for i in range(7)]
    ax.bar(range(7), [weekly.get(i,0) for i in range(7)], color=colors, alpha=0.85, width=0.6)
    ax.set_xticks(range(7)); ax.set_xticklabels(day_names)
    ax.set_title('Hafta kunlari bo\'yicha Trafik'); ax.set_ylabel('O\'rtacha Hajm')
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'weekly_pattern.png', dpi=150); plt.close(fig)

def graph_zone_comparison(df, graphs_dir):
    zone_names = {z['id']: z['name'] for z in CITY_ZONES}
    zone_avg = df.groupby('zone_id')['traffic_volume'].mean().sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    colors_list = [STYLE['orange'] if v > zone_avg.mean()*1.2
                   else STYLE['green'] if v < zone_avg.mean()*0.8
                   else STYLE['accent'] for v in zone_avg.values]
    bars = ax.barh([zone_names.get(i, str(i)) for i in zone_avg.index],
                   zone_avg.values, color=colors_list, alpha=0.85)
    ax.set_title('Zona bo\'yicha O\'rtacha Trafik Hajmi'); ax.set_xlabel('O\'rtacha Hajm')
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'zone_comparison.png', dpi=150); plt.close(fig)

def graph_monthly_trend(df, graphs_dir):
    monthly = df.groupby('month')['traffic_volume'].mean()
    month_names = ['Yan','Fev','Mar','Apr','May','Iyn','Iyl','Avg','Sen','Okt','Noy','Dek']
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.fill_between(monthly.index, monthly.values, alpha=0.2, color=STYLE['green'])
    ax.plot(monthly.index, monthly.values, color=STYLE['green'], lw=2, marker='s', ms=5)
    ax.set_xticks(range(1,13)); ax.set_xticklabels(month_names, fontsize=8)
    ax.set_title('Oylik Trafik Trendi'); ax.set_ylabel('O\'rtacha Hajm')
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'monthly_trend.png', dpi=150); plt.close(fig)

def graph_feature_importance(model, feature_cols, graphs_dir):
    coefs = np.abs(model.coef_)
    sorted_idx = np.argsort(coefs)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors_fi = [STYLE['accent2'] if c > coefs.mean() else STYLE['accent'] for c in coefs[sorted_idx]]
    ax.barh([feature_cols[i] for i in sorted_idx], coefs[sorted_idx], color=colors_fi, alpha=0.85)
    ax.set_title('Feature Importance (|koeffitsient|)'); ax.set_xlabel('|Koeffitsient|')
    _apply_dark(fig, ax); fig.tight_layout()
    fig.savefig(graphs_dir/'feature_importance.png', dpi=150); plt.close(fig)

# ── Asosiy trening funksiyasi ──────────────────────────────────────────────────
def train_and_save() -> dict:
    dataset_path, model_path, scaler_path, graphs_dir = _get_paths()
    graphs_dir.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    # Dataset
    if not dataset_path.exists():
        print("[Train] Dataset topilmadi — yaratilmoqda...")
        df_raw = generate_traffic_dataset(dataset_path)
    else:
        df_raw = pd.read_csv(dataset_path)
        if 'zone_id' not in df_raw.columns or 'day_of_month' not in df_raw.columns:
            print("[Train] Eski dataset — qayta yaratilmoqda...")
            import os; os.remove(dataset_path)
            df_raw = generate_traffic_dataset(dataset_path)
    print(f"[Train] Dataset: {len(df_raw):,} qator")

    X, y, le_weather, le_road, feature_cols = preprocess(df_raw)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    model = LinearRegression()
    model.fit(X_train_s, y_train)
    print("[Train] Model o'rgatildi ✓")

    y_pred = model.predict(X_test_s)
    mae  = float(mean_absolute_error(y_test, y_pred))
    mse  = float(mean_squared_error(y_test, y_pred))
    rmse = float(np.sqrt(mse))
    r2   = float(r2_score(y_test, y_pred))
    print(f"[Metrics] MAE={mae:.1f} | RMSE={rmse:.1f} | R²={r2:.4f}")

    with open(model_path,  'wb') as f: pickle.dump(model, f)
    with open(scaler_path, 'wb') as f: pickle.dump(scaler, f)
    meta = {
        'weather_classes':   list(le_weather.classes_),
        'road_type_classes': list(le_road.classes_),
        'feature_cols':      feature_cols,
    }
    with open(model_path.parent/'model_meta.json', 'w') as f: json.dump(meta, f)
    print(f"[Train] Model saqlandi → {model_path}")

    graph_actual_vs_predicted(y_test, y_pred, graphs_dir)
    graph_traffic_trends(df_raw, graphs_dir)
    graph_regression_scatter(y_test, y_pred, graphs_dir)
    graph_weekly_pattern(df_raw, graphs_dir)
    graph_zone_comparison(df_raw, graphs_dir)
    graph_monthly_trend(df_raw, graphs_dir)
    graph_feature_importance(model, feature_cols, graphs_dir)

    return {
        'mae': round(mae,2), 'mse': round(mse,2),
        'rmse': round(rmse,2), 'r2': round(r2,4),
        'train_samples': int(len(X_train)),
        'test_samples':  int(len(X_test)),
        'total_samples': int(len(X)),
        'feature_cols':  feature_cols,
    }

if __name__ == '__main__':
    train_and_save()
