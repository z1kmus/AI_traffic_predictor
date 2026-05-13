import json, shutil
from pathlib import Path

from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse

from .forms import PredictionForm, interval_to_hour, TIME_INTERVAL_CHOICES
from .models import TrainingRun, PredictionLog, ZonePredictionSnapshot

# ── helpers ───────────────────────────────────────────────────────────────────
def _model_exists():
    return Path(settings.MODEL_PATH).exists()

def _latest_metrics():
    run = TrainingRun.objects.first()
    if not run: return None
    return {
        'mae': run.mae, 'mse': run.mse, 'rmse': run.rmse, 'r2': run.r2_score,
        'train_samples': run.train_samples, 'test_samples': run.test_samples,
        'total_samples': run.total_samples, 'trained_at': run.trained_at,
    }

def _interval_label(idx):
    for val, label in TIME_INTERVAL_CHOICES:
        if int(val) == idx:
            parts = label.strip().split()
            for i, p in enumerate(parts):
                if '–' in p:
                    return f"{parts[i-1]} {p} {parts[i+1]}" if i > 0 else p
            return label
    h = idx // 2; m = '30' if idx % 2 else '00'
    return f"{h:02d}:{m}"

def _ensure_model():
    if not _model_exists():
        from .ml.train_model import train_and_save
        res = train_and_save()
        TrainingRun.objects.create(
            mae=res['mae'], mse=res['mse'], rmse=res['rmse'], r2_score=res['r2'],
            train_samples=res['train_samples'], test_samples=res['test_samples'],
            total_samples=res['total_samples'],
        )
        return True
    return False

def _copy_graphs():
    graphs_src = Path(settings.GRAPHS_DIR)
    static_dst = Path(settings.BASE_DIR)/'traffic_app'/'static'/'traffic_app'/'graphs'
    static_dst.mkdir(parents=True, exist_ok=True)
    urls = {}
    for fname in graphs_src.glob('*.png'):
        shutil.copy2(fname, static_dst/fname.name)
        urls[fname.stem] = f"/static/traffic_app/graphs/{fname.name}"
    return urls

# ── views ─────────────────────────────────────────────────────────────────────
def home(request):
    metrics     = _latest_metrics()
    model_ready = _model_exists()
    recent_preds = PredictionLog.objects.all()[:8]
    preds_with_label = [
        {'obj': p, 'interval_label': _interval_label(p.time_interval)}
        for p in recent_preds
    ]
    # Oxirgi snapshot xaritasi
    last_snapshot = ZonePredictionSnapshot.objects.first()
    map_html = None
    if last_snapshot:
        from .ml.map_generator import generate_traffic_map
        zone_data = json.loads(last_snapshot.results_json)
        map_html  = generate_traffic_map(zone_data)

    context = {
        'model_ready': model_ready, 'metrics': metrics,
        'preds_with_label': preds_with_label,
        'map_html': map_html,
        'last_snapshot': last_snapshot,
        'active': 'home',
    }
    return render(request, 'traffic_app/home.html', context)


def train_model(request):
    if request.method == 'POST':
        try:
            from .ml.train_model import train_and_save
            result = train_and_save()
            TrainingRun.objects.create(
                mae=result['mae'], mse=result['mse'], rmse=result['rmse'],
                r2_score=result['r2'], train_samples=result['train_samples'],
                test_samples=result['test_samples'], total_samples=result['total_samples'],
            )
            messages.success(request, f"✅ Model muvaffaqiyatli o'rgatildi! R² = {result['r2']:.4f}")
        except Exception as exc:
            messages.error(request, f"❌ Xato: {exc}")
        return redirect('home')
    return render(request, 'traffic_app/train.html', {'active': 'train'})


def statistics(request):
    if not _model_exists():
        messages.warning(request, "Model topilmadi. Avval train qiling.")
        return redirect('train_model')
    metrics = _latest_metrics()
    history = TrainingRun.objects.all()[:10]
    graph_urls = _copy_graphs()
    context = {
        'metrics': metrics, 'history': history,
        'graph_urls': graph_urls, 'active': 'statistics',
    }
    return render(request, 'traffic_app/statistics.html', context)


def predict(request):
    result = None
    zone_results = None
    map_html = None
    form = PredictionForm()

    auto_trained = _ensure_model()
    if auto_trained:
        messages.info(request, "ℹ️ Model avtomatik o'rgatildi.")

    if request.method == 'POST':
        form = PredictionForm(request.POST)
        if form.is_valid():
            from .ml.predictor import predict_traffic, predict_all_zones
            from .ml.map_generator import generate_traffic_map
            cd = form.cleaned_data
            interval_idx = int(cd['time_interval'])
            hour         = interval_to_hour(interval_idx)
            dom          = cd['day_of_month']
            dow          = int(cd['day_of_week'])
            month        = int(cd['month'])
            weather      = cd['weather']
            is_holiday   = int(cd['is_holiday'])
            is_weekend   = int(cd['is_weekend'])
            incident     = int(cd['incident'])
            zone_val     = int(cd['zone'])

            try:
                if zone_val == 0:
                    # Barcha zonalar
                    zone_results = predict_all_zones(
                        hour, dom, dow, month, weather,
                        is_holiday, is_weekend, incident)
                    map_html = generate_traffic_map(zone_results)

                    snap = ZonePredictionSnapshot.objects.create(
                        hour=hour, day_of_month=dom, day_of_week=dow, month=month,
                        weather=weather, is_holiday=bool(is_holiday),
                        is_weekend=bool(is_weekend), incident=bool(incident),
                        results_json=json.dumps(zone_results),
                    )
                    # Har zona uchun log
                    for zr in zone_results:
                        PredictionLog.objects.create(
                            time_interval=interval_idx, hour=hour,
                            day_of_month=dom, day_of_week=dow, month=month,
                            weather=weather, is_holiday=bool(is_holiday),
                            is_weekend=bool(is_weekend), incident=bool(incident),
                            zone_id=zr['zone_id'], zone_name=zr['zone_name'],
                            predicted_volume=zr['volume'], traffic_level=zr['level'],
                        )
                else:
                    result = predict_traffic(
                        hour, dom, dow, month, weather,
                        is_holiday, is_weekend, incident, zone_val)
                    result['interval_label'] = _interval_label(interval_idx)
                    PredictionLog.objects.create(
                        time_interval=interval_idx, hour=hour,
                        day_of_month=dom, day_of_week=dow, month=month,
                        weather=weather, is_holiday=bool(is_holiday),
                        is_weekend=bool(is_weekend), incident=bool(incident),
                        zone_id=zone_val, zone_name=result['zone_name'],
                        predicted_volume=result['volume'], traffic_level=result['level'],
                    )
            except Exception as exc:
                messages.error(request, str(exc))

    context = {
        'form': form, 'result': result,
        'zone_results': zone_results, 'map_html': map_html,
        'active': 'predict',
    }
    return render(request, 'traffic_app/predict.html', context)


def graphs(request):
    if not _model_exists():
        messages.warning(request, "Model topilmadi. Avval train qiling.")
        return redirect('train_model')
    graph_urls = _copy_graphs()
    context = {'graph_urls': graph_urls, 'active': 'graphs'}
    return render(request, 'traffic_app/graphs.html', context)


def map_view(request):
    """Interaktiv xarita sahifasi."""
    auto_trained = _ensure_model()
    if auto_trained:
        messages.info(request, "ℹ️ Model avtomatik o'rgatildi.")

    map_html     = None
    zone_results = None
    form         = PredictionForm(initial={'zone': '0'})

    if request.method == 'POST':
        form = PredictionForm(request.POST)
        if form.is_valid():
            from .ml.predictor import predict_all_zones
            from .ml.map_generator import generate_traffic_map
            cd = form.cleaned_data
            interval_idx = int(cd['time_interval'])
            hour = interval_to_hour(interval_idx)
            dom  = cd['day_of_month']
            dow  = int(cd['day_of_week'])
            month = int(cd['month'])
            try:
                zone_results = predict_all_zones(
                    hour, dom, dow, month,
                    cd['weather'], int(cd['is_holiday']),
                    int(cd['is_weekend']), int(cd['incident']))
                map_html = generate_traffic_map(zone_results)
                ZonePredictionSnapshot.objects.create(
                    hour=hour, day_of_month=dom, day_of_week=dow, month=month,
                    weather=cd['weather'], is_holiday=bool(cd['is_holiday']),
                    is_weekend=bool(cd['is_weekend']), incident=bool(cd['incident']),
                    results_json=json.dumps(zone_results),
                )
            except Exception as exc:
                messages.error(request, str(exc))
    else:
        # Oxirgi snapshot mavjud bo'lsa ko'rsat
        snap = ZonePredictionSnapshot.objects.first()
        if snap:
            from .ml.map_generator import generate_traffic_map
            zone_results = json.loads(snap.results_json)
            map_html     = generate_traffic_map(zone_results)

    context = {
        'form': form, 'map_html': map_html, 'zone_results': zone_results,
        'active': 'map',
    }
    return render(request, 'traffic_app/map.html', context)
