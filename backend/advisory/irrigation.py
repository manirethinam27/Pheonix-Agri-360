import numpy as np
from typing import List, Dict, Optional, Tuple
from enum import Enum


class AdvisoryLevel(str, Enum):
    ADEQUATE = "Adequate"
    MONITOR = "Monitor"
    IRRIGATE_5_DAYS = "Irrigate within 5 days"
    IRRIGATE_3_DAYS = "Irrigate within 3 days"
    IRRIGATE_NOW = "Immediate irrigation"
    CRITICAL_STRESS = "Critical stress"


STAGE_WATER_SENSITIVITY = {
    "Sowing": 0.3,
    "Emergence": 0.5,
    "Vegetative": 0.7,
    "Flowering": 0.9,
    "Grain Filling": 0.8,
    "Maturity": 0.4,
    "Harvest": 0.2,
}


class IrrigationAdvisor:
    def __init__(self):
        self.advisory_history: List[Dict] = []

    def generate_advisory(
        self,
        crop: str,
        growth_stage: str,
        ndvi_recent: List[Optional[float]],
        ndmi_recent: List[Optional[float]],
        stress_recent: List[float],
        soil_moisture_recent: List[float],
        rainfall_forecast: List[float],
        temp_forecast: List[float],
        humidity_forecast: List[float],
    ) -> Dict:
        ndvi = np.array([v if v is not None else np.nan for v in ndvi_recent], dtype=np.float64)
        ndmi = np.array([v if v is not None else np.nan for v in ndmi_recent], dtype=np.float64)
        stress = np.array(stress_recent, dtype=np.float64)
        sm = np.array(soil_moisture_recent, dtype=np.float64)
        rain = np.array(rainfall_forecast, dtype=np.float64)
        temp = np.array(temp_forecast, dtype=np.float64)
        humid = np.array(humidity_forecast, dtype=np.float64)

        ndvi_valid = ndvi[~np.isnan(ndvi)]
        ndmi_valid = ndmi[~np.isnan(ndmi)]

        ndvi_mean = float(np.mean(ndvi_valid)) if len(ndvi_valid) > 0 else 0.2
        ndmi_mean = float(np.mean(ndmi_valid)) if len(ndmi_valid) > 0 else 0.0
        stress_mean = float(np.mean(stress)) if len(stress) > 0 else 0.0
        sm_mean = float(np.mean(sm)) if len(sm) > 0 else 0.5
        rain_total = float(np.sum(rain)) if len(rain) > 0 else 0.0
        temp_mean = float(np.mean(temp)) if len(temp) > 0 else 25.0
        humid_mean = float(np.mean(humid)) if len(humid) > 0 else 60.0

        sensitivity = STAGE_WATER_SENSITIVITY.get(growth_stage, 0.5)
        ndvi_trend = 0.0
        if len(ndvi_valid) > 5:
            ndvi_trend = float(np.polyfit(np.arange(len(ndvi_valid)), ndvi_valid, 1)[0])

        ndmi_trend = 0.0
        if len(ndmi_valid) > 5:
            ndmi_trend = float(np.polyfit(np.arange(len(ndmi_valid)), ndmi_valid, 1)[0])

        water_deficit_score = (
            (1.0 - sm_mean) * 0.3
            + stress_mean * 0.3
            + (1.0 - ndmi_mean / (ndmi_mean + 0.3 + 1e-8)) * 0.2
            + (1.0 - min(rain_total, 20.0) / 20.0) * 0.1
            + (temp_mean / 40.0) * 0.05
            + (1.0 - humid_mean / 100.0) * 0.05
        )
        water_deficit_score = water_deficit_score * (0.5 + sensitivity * 0.5)
        water_deficit_score = np.clip(water_deficit_score, 0.0, 1.0)

        if water_deficit_score < 0.2:
            level = AdvisoryLevel.ADEQUATE
            action = "No irrigation needed. Soil moisture is sufficient."
        elif water_deficit_score < 0.35:
            level = AdvisoryLevel.MONITOR
            action = "Monitor soil moisture. No immediate action needed."
        elif water_deficit_score < 0.5:
            level = AdvisoryLevel.IRRIGATE_5_DAYS
            action = "Plan irrigation within the next 5 days. Soil moisture declining."
        elif water_deficit_score < 0.65:
            level = AdvisoryLevel.IRRIGATE_3_DAYS
            action = "Schedule irrigation within 3 days. Water deficit developing."
        elif water_deficit_score < 0.8:
            level = AdvisoryLevel.IRRIGATE_NOW
            action = "Immediate irrigation recommended. Crop showing water stress signs."
        else:
            level = AdvisoryLevel.CRITICAL_STRESS
            action = "CRITICAL: Irrigate immediately. Severe water stress detected."

        alert = level in [
            AdvisoryLevel.IRRIGATE_3_DAYS,
            AdvisoryLevel.IRRIGATE_NOW,
            AdvisoryLevel.CRITICAL_STRESS,
        ]

        advisory = {
            "level": level.value,
            "score": float(round(water_deficit_score, 4)),
            "action": action,
            "alert": alert,
            "details": {
                "crop": crop,
                "growth_stage": growth_stage,
                "ndvi_mean": ndvi_mean,
                "ndmi_mean": ndmi_mean,
                "stress_mean": stress_mean,
                "soil_moisture_mean": sm_mean,
                "rainfall_7day_total": rain_total,
                "temperature_mean": temp_mean,
                "humidity_mean": humid_mean,
                "ndvi_trend": ndvi_trend,
                "ndmi_trend": ndmi_trend,
                "water_deficit_score": float(round(water_deficit_score, 4)),
                "stage_sensitivity": sensitivity,
            },
        }
        return advisory

    def generate_plot_advisories(
        self,
        plots: List[Dict],
        predicted_crops: List[str],
        predicted_stages: List[str],
        window: int = 30,
    ) -> List[Dict]:
        advisories = []
        for i, plot in enumerate(plots):
            crop = predicted_crops[i] if i < len(predicted_crops) else "Unknown"
            stage = predicted_stages[i] if i < len(predicted_stages) else "Vegetative"

            ndvi = plot.get("ndvi_observed", [])
            ndmi = plot.get("ndmi_observed", [])
            stress = plot.get("stress_daily", [])
            sm = plot.get("soil_moisture", [])
            rain = plot.get("rainfall", [])
            temp = plot.get("temperature", [])
            humid = plot.get("humidity", [])

            advisory = self.generate_advisory(
                crop=crop,
                growth_stage=stage,
                ndvi_recent=ndvi[-window:] if len(ndvi) >= window else ndvi,
                ndmi_recent=ndmi[-window:] if len(ndmi) >= window else ndmi,
                stress_recent=stress[-window:] if len(stress) >= window else stress,
                soil_moisture_recent=sm[-window:] if len(sm) >= window else sm,
                rainfall_forecast=rain[-7:] if len(rain) >= 7 else rain,
                temp_forecast=temp[-7:] if len(temp) >= 7 else temp,
                humidity_forecast=humid[-7:] if len(humid) >= 7 else humid,
            )
            advisory["plot_id"] = plot.get("plot_id", i)
            advisories.append(advisory)

        return advisories

    def evaluate_advisories(
        self,
        advisories: List[Dict],
        plots: List[Dict],
    ) -> Dict:
        alerts = [a.get("alert", False) for a in advisories]
        stress_truth = []
        for plot in plots:
            st = plot.get("stress_truth", [])
            stress_truth.append(float(np.mean(st[-30:])) > 0.1 if len(st) > 0 else False)

        from ..ml.metrics import MetricsCalculator
        return MetricsCalculator.advisory_metrics(alerts, stress_truth)
