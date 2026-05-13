# TrafficAI Toshkent — Traffic Prediction System

🚦 A full-stack Django web application that predicts traffic volume across 10 districts of Toshkent using machine learning. Features an interactive dark-mode dashboard, real-time prediction maps with Folium, detailed ML metrics, and data visualizations.

**Technology Stack:** Django • scikit-learn • pandas • Folium • Matplotlib • TailwindCSS

---

## ✨ Features

- 📊 **ML Model** — Linear Regression predictor trained on 8,760 hourly records
- 🗺️ **Interactive Maps** — Folium-based traffic visualization with heatmaps & markers
- 📈 **Dashboard** — Real-time model metrics (MAE, MSE, RMSE, R²)
- 🎯 **Predictions** — Single-zone or all-zones traffic forecasting
- 📅 **Context-Aware** — Hour, day-of-week, month, weather, holidays, incidents
- 🌙 **Dark Mode UI** — Modern dark-themed interface with TailwindCSS
- 💾 **Persistent Data** — SQLite database for prediction history & training runs
- 🎨 **Visualizations** — Matplotlib charts showing model performance

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip / virtual environment

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/traffic-predictor.git
cd traffic-predictor

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start development server
python manage.py runserver
```

Open **http://localhost:8000** in your browser.

---

## 📁 Project Structure

```
traffic_predictor/
├── traffic_project/               ← Django settings & URL router
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── traffic_app/                   ← Main application
│   ├── ml/
│   │   ├── dataset/               ← Generated traffic_data.csv
│   │   ├── model/                 ← Trained model + scaler (.pkl)
│   │   ├── graphs/                ← Matplotlib PNG outputs
│   │   ├── generate_dataset.py
│   │   ├── train_model.py
│   │   ├── predictor.py
│   │   └── map_generator.py       ← Folium map creation
│   ├── templates/traffic_app/
│   │   ├── base.html
│   │   ├── home.html              ← Dashboard
│   │   ├── map.html               ← Interactive map page
│   │   ├── train.html             ← Model training interface
│   │   ├── predict.html           ← Prediction form
│   │   ├── statistics.html        ← ML metrics
│   │   └── graphs.html            ← Chart visualization
│   ├── static/traffic_app/
│   │   ├── css/
│   │   ├── js/
│   │   ├── images/
│   │   └── graphs/                ← Served PNG files
│   ├── management/commands/
│   │   └── train_traffic_model.py
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   └── apps.py
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📍 Pages & Routes

| Route | Feature |
|-------|---------|
| `/` | **Home/Dashboard** — Model status, recent predictions, latest map |
| `/map/` | **Interactive Map** — Real-time traffic visualization across 10 zones |
| `/predict/` | **Prediction** — Single zone or all zones forecast form |
| `/stats/` | **Statistics** — Detailed model metrics & training history |
| `/graphs/` | **Visualizations** — Matplotlib charts (loss, metrics, features) |
| `/train/` | **Training** — Trigger model training/retraining |

---

## ⚙️ Installation (Detailed)

### 1. Clone & setup environment

```bash
git clone https://github.com/yourusername/traffic-predictor.git
cd traffic-predictor

python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize database

```bash
python manage.py migrate
```

### 4. Run development server

```bash
python manage.py runserver
```

Visit **http://localhost:8000** — the model will auto-train on first access to `/predict/` or `/map/`.

To manually train beforehand:
```bash
python manage.py train_traffic_model
```

---

## 🧠 How It Works

### Model Training Pipeline

1. **Data Generation** (`ml/generate_dataset.py`)
   - Synthetic dataset: 8,760 hourly records (365 days × 24 hours)
   - Features: hour, day-of-week, month, weather, holiday flag, weekend flag, incident flag
   - Target: traffic volume (vehicles/hour)
   - Saved to `ml/dataset/traffic_data.csv`

2. **Data Preprocessing** (`ml/train_model.py`)
   - Weather strings encoded via `LabelEncoder`
   - Missing values imputed with column medians
   - Features normalized with `StandardScaler`
   - 80/20 train/test split

3. **Model Training**
   - Algorithm: `sklearn.linear_model.LinearRegression`
   - Metrics tracked: MAE, MSE, RMSE, R²
   - Artifacts saved:
     - `model/traffic_model.pkl` — trained model
     - `model/scaler.pkl` — feature scaler
     - `model/model_meta.json` — label encoder classes
   - Plots saved to `ml/graphs/` (loss curves, feature importance, residuals)

### Prediction Flow

1. User fills prediction form (time, date, weather, incident, zone)
2. `predict_all_zones()` or `predict_traffic()` invoked
3. Features encoded, scaled, passed to model
4. Volume predicted, traffic level assigned based on ranges
5. Prediction logged to database (`PredictionLog`)
6. Result sent to view & rendered in template

### Map Generation

- **Engine**: Folium (Leaflet.js wrapper)
- **Layers**:
  - CartoDB Dark tile base map
  - HeatMap layer (traffic volume density)
  - Markers for each zone with popups & info
  - Circle markers (radius = volume, color = traffic level)
  - Layer control for toggle

---

## 📦 Running the Server

```bash
# Development (auto-reload on code changes)
python manage.py runserver

# Production-like (gunicorn)
pip install gunicorn
gunicorn traffic_project.wsgi
```

---

## 🗄️ Database

**Models:**
- `TrainingRun` — model metrics & timestamps
- `PredictionLog` — individual predictions with all parameters  
- `ZonePredictionSnapshot` — all-zones batch predictions (JSON stored)

View admin interface: **http://localhost:8000/admin/** (create superuser first)

```bash
python manage.py createsuperuser
```

---

## Pages

| URL | Description |
|-----|-------------|
| `/` | Dashboard — model status, metrics summary, recent predictions |
| `/train/` | Trigger model training (or re-training) |
| `/stats/` | Detailed MAE / MSE / RMSE / R² metrics + training history |
| `/predict/` | Interactive prediction form |
| `/graphs/` | Matplotlib visualisation charts |

---

## How Graphs Are Displayed

1. `train_model.py` generates four dark-themed PNG files using `matplotlib` with `Agg` (non-interactive) backend and saves them to `ml/graphs/`  
2. The `graphs` view copies each PNG from `ml/graphs/` into `static/traffic_app/graphs/` so Django's static file server can expose them  
3. Each `<img src="...">` tag in `graphs.html` points to the `/static/traffic_app/graphs/<name>.png` URL

---

## How TailwindCSS Is Configured

The project uses the **Tailwind CDN play script** (`https://cdn.tailwindcss.com`) — no Node.js or build step required.

Custom config is passed inline:

```html
<script>
  tailwind.config = {
    darkMode: 'class',
    theme: {
      extend: {
        fontFamily: {
          sans: ['DM Sans', 'sans-serif'],
          mono: ['Space Mono', 'monospace'],
        }
      }
    }
  }
</script>
```

The `<html>` tag carries the `dark` class, enabling dark-mode utilities (`dark:bg-...`, etc.) globally. Custom component classes (`.form-input`, `.card-hover`, `.gradient-text`, etc.) are added via a `<style>` block in `base.html`.

---

## Tech Stack

| Layer | Library |
|-------|---------|
| Web framework | Django 4.2 |
| Data manipulation | pandas, numpy |
| Machine Learning | scikit-learn |
| Visualisation | matplotlib |
| Styling | TailwindCSS (CDN) |
| Model serialisation | pickle (stdlib) |
| Database | SQLite (default Django) |

---

## License

MIT
