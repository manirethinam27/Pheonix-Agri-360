import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class CropParameters:
    name: str
    typical_duration: int
    peak_ndvi: float
    growth_rate: float
    water_requirement: float
    stress_tolerance: float
    varieties: List[str]
    ndvi_base: float = 0.1
    senescence_rate: float = 0.03
    ndmi_base: float = -0.1
    ndmi_peak: float = 0.4


class CropModels:
    CROP_PARAMS: Dict[str, CropParameters] = {
        "Rice": CropParameters(
            name="Rice",
            typical_duration=150,
            peak_ndvi=0.85,
            growth_rate=0.08,
            water_requirement=1200.0,
            stress_tolerance=0.3,
            varieties=["Early", "Medium", "Late"],
            senescence_rate=0.025,
        ),
        "Wheat": CropParameters(
            name="Wheat",
            typical_duration=120,
            peak_ndvi=0.82,
            growth_rate=0.10,
            water_requirement=600.0,
            stress_tolerance=0.5,
            varieties=["Early", "Medium", "Late"],
            senescence_rate=0.035,
        ),
        "Cotton": CropParameters(
            name="Cotton",
            typical_duration=165,
            peak_ndvi=0.78,
            growth_rate=0.06,
            water_requirement=800.0,
            stress_tolerance=0.6,
            varieties=["Early", "Medium", "Late"],
            senescence_rate=0.02,
        ),
        "Sugarcane": CropParameters(
            name="Sugarcane",
            typical_duration=330,
            peak_ndvi=0.88,
            growth_rate=0.04,
            water_requirement=1800.0,
            stress_tolerance=0.4,
            varieties=["Early", "Medium", "Late"],
            senescence_rate=0.015,
        ),
    }

    VARIETY_MULTIPLIERS = {"Early": 0.8, "Medium": 1.0, "Late": 1.2}

    @classmethod
    def get_params(cls, crop_name: str) -> CropParameters:
        if crop_name not in cls.CROP_PARAMS:
            raise ValueError(f"Unknown crop: {crop_name}. Supported: {list(cls.CROP_PARAMS.keys())}")
        return cls.CROP_PARAMS[crop_name]

    @classmethod
    def get_duration(cls, crop_name: str, variety: str) -> int:
        params = cls.get_params(crop_name)
        mult = cls.VARIETY_MULTIPLIERS.get(variety, 1.0)
        return int(params.typical_duration * mult)

    @classmethod
    def compute_ndvi(
        cls,
        crop_name: str,
        variety: str,
        days: int,
        stress_daily: Optional[np.ndarray] = None,
        rng: Optional[np.random.Generator] = None,
    ) -> np.ndarray:
        params = cls.get_params(crop_name)
        duration = cls.get_duration(crop_name, variety)
        t = np.arange(days)
        t0 = duration * 0.35
        k = params.growth_rate * (1.0 + 0.2 * (cls.VARIETY_MULTIPLIERS.get(variety, 1.0) - 1.0))

        ndvi = np.full(days, params.ndvi_base, dtype=np.float64)
        growth_phase = t <= duration
        logistic = params.peak_ndvi / (1.0 + np.exp(-k * (t[growth_phase] - t0)))
        ndvi[growth_phase] = params.ndvi_base + (logistic - params.ndvi_base)

        if duration < days:
            post_dur = t > duration
            days_since_peak = t[post_dur] - duration
            ndvi[post_dur] = params.peak_ndvi * np.exp(-params.senescence_rate * days_since_peak)
            ndvi[post_dur] = np.maximum(ndvi[post_dur], params.ndvi_base * 0.5)

        if stress_daily is not None:
            stress_factor = np.clip(1.0 - stress_daily * (1.0 - params.stress_tolerance), 0.2, 1.0)
            ndvi = ndvi * stress_factor

        noise = np.zeros(days)
        if rng is not None:
            noise = rng.normal(0, 0.01, days)
        ndvi = np.clip(ndvi + noise, 0.0, 1.0)
        return ndvi

    @classmethod
    def compute_ndmi(
        cls,
        crop_name: str,
        variety: str,
        days: int,
        ndvi: np.ndarray,
        stress_daily: Optional[np.ndarray] = None,
        soil_water_holding: float = 0.5,
        rng: Optional[np.random.Generator] = None,
    ) -> np.ndarray:
        params = cls.get_params(crop_name)
        duration = cls.get_duration(crop_name, variety)
        t = np.arange(days)

        ndmi_base = params.ndmi_base
        ndmi_peak = params.ndmi_peak
        soil_factor = np.clip(soil_water_holding, 0.2, 0.8)

        ndmi = np.full(days, ndmi_base, dtype=np.float64)
        scaled_ndvi = (ndvi - params.ndvi_base) / (params.peak_ndvi - params.ndvi_base + 1e-8)
        ndmi = ndmi_base + (ndmi_peak - ndmi_base) * scaled_ndvi * soil_factor

        ndmi = np.clip(ndmi, -0.3, 0.6)

        if stress_daily is not None:
            ndmi_stress = stress_daily * (1.5 - soil_factor)
            ndmi = ndmi - ndmi_stress * 0.15
            ndmi = np.clip(ndmi, -0.3, 0.6)

        noise = np.zeros(days)
        if rng is not None:
            noise = rng.normal(0, 0.008, days)
        ndmi = np.clip(ndmi + noise, -0.3, 0.6)
        return ndmi
