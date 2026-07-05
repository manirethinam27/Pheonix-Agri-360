import numpy as np
from typing import List, Dict, Optional
from scipy import stats, fft
import warnings


class FeatureEngineer:
    @staticmethod
    def extract_features(
        ndvi_observed: List[Optional[float]],
        ndmi_observed: List[Optional[float]],
        rainfall: List[float],
        temperature: List[float],
        humidity: List[float],
        solar_radiation: List[float],
        evapotranspiration: List[float],
        soil_moisture: List[float],
    ) -> Dict[str, float]:
        ndvi = np.array([v if v is not None else np.nan for v in ndvi_observed], dtype=np.float64)
        ndmi = np.array([v if v is not None else np.nan for v in ndmi_observed], dtype=np.float64)
        rain = np.array(rainfall, dtype=np.float64)
        temp = np.array(temperature, dtype=np.float64)
        humid = np.array(humidity, dtype=np.float64)
        solar = np.array(solar_radiation, dtype=np.float64)
        et = np.array(evapotranspiration, dtype=np.float64)
        sm = np.array(soil_moisture, dtype=np.float64)

        features: Dict[str, float] = {}

        ndvi_valid = ndvi[~np.isnan(ndvi)]
        ndmi_valid = ndmi[~np.isnan(ndmi)]

        if len(ndvi_valid) == 0:
            ndvi_valid = np.array([0.1])
        if len(ndmi_valid) == 0:
            ndmi_valid = np.array([-0.1])

        features["ndvi_max"] = float(np.max(ndvi_valid))
        features["ndvi_min"] = float(np.min(ndvi_valid))
        features["ndvi_mean"] = float(np.mean(ndvi_valid))
        features["ndvi_std"] = float(np.std(ndvi_valid))
        features["ndvi_peak_day"] = float(np.argmax(ndvi_valid)) if len(ndvi_valid) > 1 else 0.0
        features["ndvi_auc"] = float(np.trapz(ndvi_valid)) if len(ndvi_valid) > 1 else 0.0

        features["ndmi_max"] = float(np.max(ndmi_valid))
        features["ndmi_min"] = float(np.min(ndmi_valid))
        features["ndmi_mean"] = float(np.mean(ndmi_valid))
        features["ndmi_std"] = float(np.std(ndmi_valid))
        features["ndmi_integral"] = float(np.trapz(ndmi_valid)) if len(ndmi_valid) > 1 else 0.0

        if len(ndvi_valid) > 5:
            half = len(ndvi_valid) // 2
            features["ndvi_growth_slope"] = float(
                np.polyfit(np.arange(half), ndvi_valid[:half], 1)[0]
            ) if half > 1 else 0.0
            features["ndvi_decline_slope"] = float(
                np.polyfit(np.arange(len(ndvi_valid) - half), ndvi_valid[half:], 1)[0]
            ) if len(ndvi_valid) - half > 1 else 0.0
        else:
            features["ndvi_growth_slope"] = 0.0
            features["ndvi_decline_slope"] = 0.0

        features["ndvi_skewness"] = float(stats.skew(ndvi_valid)) if len(ndvi_valid) > 2 else 0.0
        features["ndvi_kurtosis"] = float(stats.kurtosis(ndvi_valid)) if len(ndvi_valid) > 3 else 0.0

        features["ndmi_recovery_rate"] = 0.0
        if len(ndmi_valid) > 10:
            mid = len(ndmi_valid) // 2
            pre = ndmi_valid[:mid]
            post = ndmi_valid[mid:]
            if len(pre) > 1 and len(post) > 1:
                pre_min = np.min(pre)
                post_max = np.max(post)
                features["ndmi_recovery_rate"] = float(max(0, post_max - pre_min))

        missing_pct = float(np.sum(np.isnan(ndvi)) / len(ndvi))
        features["missing_pct"] = missing_pct

        gap_lengths = []
        current_gap = 0
        for v in ndvi:
            if np.isnan(v):
                current_gap += 1
            else:
                if current_gap > 0:
                    gap_lengths.append(current_gap)
                current_gap = 0
        if current_gap > 0:
            gap_lengths.append(current_gap)
        features["longest_gap"] = float(max(gap_lengths)) if gap_lengths else 0.0
        features["num_gaps"] = float(len(gap_lengths))

        features["rainfall_total"] = float(np.sum(rain))
        features["rainfall_mean"] = float(np.mean(rain))
        features["rainfall_std"] = float(np.std(rain))
        features["temp_mean"] = float(np.mean(temp))
        features["temp_max"] = float(np.max(temp))
        features["temp_std"] = float(np.std(temp))
        features["humidity_mean"] = float(np.mean(humid))
        features["solar_mean"] = float(np.mean(solar))
        features["et_mean"] = float(np.mean(et))
        features["soil_moisture_mean"] = float(np.mean(sm))
        features["soil_moisture_min"] = float(np.min(sm))

        if len(ndvi_valid) > 10:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    n_fft = min(32, len(ndvi_valid))
                    fft_coeffs = np.abs(fft.fft(ndvi_valid[:n_fft]))
                    features["fft_dominant"] = float(np.argmax(fft_coeffs[1:]) + 1) if len(fft_coeffs) > 1 else 0.0
                    features["fft_energy"] = float(np.sum(fft_coeffs ** 2))
                except Exception:
                    features["fft_dominant"] = 0.0
                    features["fft_energy"] = 0.0
        else:
            features["fft_dominant"] = 0.0
            features["fft_energy"] = 0.0

        if len(ndvi_valid) > 3:
            rolling = np.convolve(ndvi_valid, np.ones(3) / 3, mode="valid")
            features["ndvi_rolling_mean"] = float(np.mean(rolling))
            features["ndvi_rolling_std"] = float(np.std(rolling))
        else:
            features["ndvi_rolling_mean"] = 0.0
            features["ndvi_rolling_std"] = 0.0

        features["ndvi_range"] = features["ndvi_max"] - features["ndvi_min"]
        features["ndmi_range"] = features["ndmi_max"] - features["ndmi_min"]

        return features

    @staticmethod
    def extract_features_batch(plots: List[Dict]) -> np.ndarray:
        feature_list = []
        for plot in plots:
            feats = FeatureEngineer.extract_features(
                ndvi_observed=plot.get("ndvi_observed", []),
                ndmi_observed=plot.get("ndmi_observed", []),
                rainfall=plot.get("rainfall", []),
                temperature=plot.get("temperature", []),
                humidity=plot.get("humidity", []),
                solar_radiation=plot.get("solar_radiation", []),
                evapotranspiration=plot.get("evapotranspiration", []),
                soil_moisture=plot.get("soil_moisture", []),
            )
            feature_list.append(list(feats.values()))
        return np.array(feature_list)

    @staticmethod
    def get_feature_names() -> List[str]:
        return [
            "ndvi_max", "ndvi_min", "ndvi_mean", "ndvi_std", "ndvi_peak_day",
            "ndvi_auc", "ndmi_max", "ndmi_min", "ndmi_mean", "ndmi_std",
            "ndmi_integral", "ndvi_growth_slope", "ndvi_decline_slope",
            "ndvi_skewness", "ndvi_kurtosis", "ndmi_recovery_rate",
            "missing_pct", "longest_gap", "num_gaps",
            "rainfall_total", "rainfall_mean", "rainfall_std",
            "temp_mean", "temp_max", "temp_std",
            "humidity_mean", "solar_mean", "et_mean",
            "soil_moisture_mean", "soil_moisture_min",
            "fft_dominant", "fft_energy",
            "ndvi_rolling_mean", "ndvi_rolling_std",
            "ndvi_range", "ndmi_range",
        ]
