# AgriSense AI

## Simulated Satellite-Index Crop Classification & Growth-Stage Aware Water-Deficit Advisory

**Track:** Smart Agriculture, Precision Farming, Climate Action, Environmental Sustainability

---

## Project Overview

AgriSense AI is a demonstration platform for smart agriculture that uses synthetically generated satellite vegetation indices (NDVI, NDMI) to perform crop classification, growth stage estimation, and water-deficit advisory generation. The entire pipeline — from data generation to machine learning inference — is simulated using realistic mathematical models.

### Simulation Notice

> All vegetation, moisture, crop-growth, weather, and water-stress data shown in this application are synthetically generated for demonstration purposes only. They are not derived from real satellite imagery or validated agronomic observations.

---

## Architecture

```
smart-irrigation/
├── frontend/                  # React 19 + Vite + TypeScript + Tailwind CSS
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Route pages
│   │   ├── hooks/             # React Query hooks
│   │   ├── utils/             # API client, icons
│   │   └── types/             # TypeScript interfaces
│   └── ...
├── backend/
│   ├── simulator/             # Data generation engine
│   │   ├── crop_models.py     # Logistic growth curves
│   │   ├── weather.py         # Seasonal weather generator
│   │   ├── soil.py            # Soil moisture simulation
│   │   ├── stress.py          # Water stress engine
│   │   ├── noise.py           # Gaussian noise model
│   │   ├── cloud_gap.py       # Satellite cloud obscuration
│   │   ├── satellite.py       # Overpass simulation
│   │   ├── growth_stage.py    # Phenological stages
│   │   └── generator.py       # Dataset orchestrator
│   ├── ml/                    # Machine learning pipeline
│   │   ├── feature_engineering.py  # 36 engineered features
│   │   ├── classifier.py      # Random Forest crop classifier
│   │   ├── stage_estimator.py # Gradient Boosting stage estimator
│   │   └── metrics.py         # Evaluation metrics
│   ├── advisory/              # Advisory engine
│   │   └── irrigation.py      # Growth-stage aware irrigation advisor
│   ├── api/                   # FastAPI REST API
│   │   ├── routes.py          # API endpoints
│   │   └── schemas.py         # Pydantic models
│   ├── models/                # Serialized models
│   ├── output/                # Generated datasets
│   └── tests/                 # Unit tests
├── docker-compose.yml         # One-command deployment
├── Dockerfile.backend
├── Dockerfile.frontend
└── requirements.txt
```

---

## Simulator Design

### Crop Growth Curve

The Normalized Difference Vegetation Index (NDVI) follows a logistic growth curve during the vegetative phase and exponential decay during senescence:

**Logistic Growth Phase:**
$$NDVI(t) = \frac{L}{1 + e^{-k(t - t_0)}} + NDVI_{base}$$

Where:
- $L$ = Peak NDVI (crop-specific: Rice=0.85, Wheat=0.82, Cotton=0.78, Sugarcane=0.88)
- $k$ = Growth rate (crop-specific)
- $t_0$ = Inflection point (typically at 35% of duration)
- $NDVI_{base}$ = Baseline NDVI (0.1)

**Senescence Phase:**
$$NDVI(t) = NDVI_{peak} \cdot e^{-\lambda(t - t_{peak})}$$

Where $\lambda$ is the senescence rate.

### NDMI Simulation

The Normalized Difference Moisture Index (NDMI) is derived from NDVI with soil-specific scaling:

$$NDMI(t) = NDMI_{base} + (NDMI_{peak} - NDMI_{base}) \cdot \frac{NDVI(t) - NDVI_{base}}{NDVI_{peak} - NDVI_{base}} \cdot S_{whc}$$

Where $S_{whc}$ is the soil water holding capacity.

NDMI responds to stress before NDVI, with a lead time of several days.

### Weather Model

Daily weather follows seasonal sinusoidal patterns with clustered rainfall:

- **Rainfall:** $R(t) = 3 + 8 \cdot \sin(\pi t / (days \cdot 0.6)) + \text{cluster\_events} + \text{noise}$
- **Temperature:** $T(t) = 28 + 8 \cdot \sin(\pi t / days - 0.5) + \text{daily\_variation}$
- **Humidity:** $H(t) = 60 + 20 \cdot \sin(\pi t / (days \cdot 0.7)) + \text{noise}$
- **Solar Radiation:** Follows seasonal trend with daily noise
- **Evapotranspiration:** Derived from temperature and humidity

### Water Stress Model

Stress is computed from three components:
- **Moisture deficit:** $\text{stress}_m = \max(0, 1 - \frac{soil\_moisture}{0.5})$
- **Temperature stress:** $\text{stress}_t = \max(0, \frac{temp - 35}{15})$
- **Drought stress:** $\text{stress}_d = \max(0, 1 - \frac{rainfall}{WR/days \cdot 2})$

Combined: $\text{stress} = 0.5 \cdot \text{stress}_m + 0.2 \cdot \text{stress}_t + 0.3 \cdot \text{stress}_d$

Drought events are added as clustered periods with configurable severity.

### Cloud Gap Model

Clouds obscure satellite observations in clustered blocks of 3-8 days. The satellite revisit interval (configurable: 5, 8, 10, 16 days) determines the base observation schedule. Cloud probability (configurable 0-1) determines whether a scheduled observation is obscured.

### Noise Model

Gaussian noise with configurable sigma (0.01-0.2) is added to observed values:

$$NDVI_{noisy} = NDVI_{clean} + \mathcal{N}(0, \sigma)$$

---

## Feature Engineering (36 Features)

| Category | Features |
|----------|----------|
| NDVI Statistics | max, min, mean, std, range, peak_day, AUC |
| NDMI Statistics | max, min, mean, std, range, integral |
| Temporal Dynamics | growth_slope, decline_slope, recovery_rate |
| Distribution | skewness, kurtosis |
| Cloud/Missing | missing_pct, longest_gap, num_gaps |
| Weather | rainfall total/mean/std, temp mean/max/std |
| Environment | humidity_mean, solar_mean, ET_mean |
| Soil | soil_moisture_mean, soil_moisture_min |
| Spectral | FFT dominant frequency, FFT energy |
| Rolling | ndvi_rolling_mean, ndvi_rolling_std |

---

## ML Pipeline

### Crop Classification
- **Model:** Random Forest (50-200 trees, max_depth=5-20)
- **Input:** 36 engineered features from observed (noisy) time series
- **Output:** Rice, Wheat, Cotton, or Sugarcane with confidence scores
- **Training:** Trained on observed data only (never uses clean curves)

### Growth Stage Estimation
- **Model:** Gradient Boosting Classifier (100 estimators, max_depth=4)
- **Input:** Windowed NDVI/NDMI statistics (mean, std, max, min, valid_ratio, slope)
- **Output:** Sowing, Emergence, Vegetative, Flowering, Grain Filling, Maturity, Harvest
- **Training:** Trained on observed features with simulator ground truth stages

### Water Advisory Engine
- **Input:** Predicted crop, predicted stage, NDMI trend, stress trend, weather forecast
- **Logic:** Multi-factor water deficit score combining soil moisture, stress, NDMI, rainfall, temperature, humidity, stage sensitivity
- **Output Levels:** Adequate, Monitor, Irrigate within 5 days, Irrigate within 3 days, Immediate irrigation, Critical stress

---

## Evaluation Metrics

- **Crop Classification:** Accuracy, Precision, Recall, F1, Confusion Matrix, ROC AUC
- **Growth Stage:** Accuracy, Precision, Recall, F1, Confusion Matrix
- **Advisory:** False Alarms (FP), Miss Rate (FN/FN+TP), Precision, Recall, F1
- **Robustness:** Accuracy vs Noise, Accuracy vs Cloud Probability

---

## API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/simulate` | Generate new simulated season |
| POST | `/api/classify` | Run crop classification |
| POST | `/api/stage` | Estimate growth stages |
| POST | `/api/advisory` | Generate irrigation advisories |
| GET | `/api/metrics` | Get comprehensive evaluation metrics |
| GET | `/api/plots` | List all plots |
| GET | `/api/plot/{id}` | Get plot details |
| GET | `/api/download` | Download dataset as JSON |

Full Swagger documentation at `http://localhost:8000/docs`

---

## Docker Instructions

```bash
# Build and run all services
docker compose up --build

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# Swagger Docs: http://localhost:8000/docs
```

---

## Quick Start (without Docker)

### Backend
```bash
cd smart-irrigation
pip install -r requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd smart-irrigation/frontend
npm install
npm run dev
```

---

## Live Demo Workflow

1. **Generate Season:** Click "Generate New Season" on Simulator page
2. **View Curves:** Dashboard shows NDVI/NDMI statistics
3. **Cloud Gaps:** Applied automatically during generation
4. **Classify Crops:** Click "Run Crop Classification" on Classification page
5. **Review Results:** Confusion matrix, accuracy, feature importance
6. **Estimate Stages:** Click "Estimate Growth Stages" on Growth Stage page
7. **Get Advisories:** Click "Generate Water Advisories" on Advisory page
8. **Evaluate:** Metrics page shows noise/cloud robustness
9. **Tune Parameters:** Adjust noise, cloud, stress sliders — regenerate and observe accuracy changes

---

## Supported Crops

| Crop | Duration | Peak NDVI | Water Requirement | Stress Tolerance |
|------|----------|-----------|-------------------|-----------------|
| Rice | 150 days | 0.85 | 1200 mm | Low (0.3) |
| Wheat | 120 days | 0.82 | 600 mm | Medium (0.5) |
| Cotton | 165 days | 0.78 | 800 mm | High (0.6) |
| Sugarcane | 330 days | 0.88 | 1800 mm | Medium-Low (0.4) |

## Soil Types

| Soil | Water Holding | Drainage | Infiltration | Evaporation |
|------|--------------|----------|-------------|-------------|
| Clay | 0.70 | 0.15 | 0.05 | 0.30 |
| Loamy | 0.50 | 0.40 | 0.30 | 0.50 |
| Sandy | 0.25 | 0.70 | 0.60 | 0.70 |
| Black | 0.65 | 0.25 | 0.15 | 0.35 |

---

## Future Work

- Integration with real satellite imagery APIs
- Deep learning models (LSTM, Transformer) for time series
- Multi-spectral band simulation
- Real-time weather API integration
- Mobile app for field irrigation alerts
- Carbon sequestration estimation
- Yield prediction models

---

## License

MIT License

## Authors

AgriSense AI Team - Hackathon Project
"# Pheonix-Agri-360" 
