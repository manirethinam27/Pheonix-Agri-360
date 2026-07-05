import numpy as np
import json
import os
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta

from .crop_models import CropModels
from .weather import WeatherGenerator
from .soil import SoilSimulator
from .stress import WaterStressEngine
from .noise import NoiseModel
from .cloud_gap import CloudGapGenerator
from .satellite import SatelliteSimulator
from .growth_stage import GrowthStageGenerator, STAGES


@dataclass
class PlotData:
    plot_id: int
    coordinates: Dict[str, float]
    crop: str
    variety: str
    soil: str
    planting_date: str
    duration: int
    days: int
    ndvi_clean: List[float]
    ndvi_observed: List[float]
    ndmi_clean: List[float]
    ndmi_observed: List[float]
    rainfall: List[float]
    temperature: List[float]
    humidity: List[float]
    solar_radiation: List[float]
    evapotranspiration: List[float]
    soil_moisture: List[float]
    stress_daily: List[float]
    stress_truth: List[float]
    growth_stages: Dict[str, Dict[str, Any]]
    stage_indices: List[int]
    gaps: List[List[int]]
    obs_mask: List[bool]


@dataclass
class SeasonData:
    season_id: str
    created_at: str
    num_plots: int
    config: Dict[str, Any]
    plots: List[Dict[str, Any]]
    metrics: Optional[Dict[str, Any]] = None


class DatasetGenerator:
    CROPS = ["Rice", "Wheat", "Cotton", "Sugarcane"]
    SOILS = ["Clay", "Loamy", "Sandy", "Black"]
    VARIETIES = ["Early", "Medium", "Late"]

    def __init__(
        self,
        num_plots: int = 1000,
        random_seed: int = 42,
        noise_sigma: float = 0.02,
        cloud_probability: float = 0.3,
        stress_severity: float = 0.6,
        revisit_interval: int = 5,
        weather_intensity: float = 1.0,
    ):
        self.num_plots = num_plots
        self.random_seed = random_seed
        self.noise_sigma = noise_sigma
        self.cloud_probability = cloud_probability
        self.stress_severity = stress_severity
        self.revisit_interval = revisit_interval
        self.weather_intensity = weather_intensity
        self.rng = np.random.default_rng(random_seed)

    def generate_season(self) -> SeasonData:
        plots: List[PlotData] = []
        max_days = 366

        weather_gen = WeatherGenerator(rng=self.rng)
        stress_engine = WaterStressEngine(rng=self.rng)
        satellite = SatelliteSimulator(rng=self.rng)

        for i in range(self.num_plots):
            crop = self.rng.choice(self.CROPS)
            variety = self.rng.choice(self.VARIETIES)
            soil = self.rng.choice(self.SOILS)

            params = CropModels.get_params(crop)
            duration = CropModels.get_duration(crop, variety)

            lat = self.rng.uniform(8.0, 32.0)
            lng = self.rng.uniform(68.0, 98.0)
            planting_date = datetime(2024, 1, 1) + timedelta(days=int(self.rng.integers(0, 90)))

            weather = weather_gen.generate(max_days, self.weather_intensity, self.stress_severity)
            rainfall = np.array(weather["rainfall"])
            temperature = np.array(weather["temperature"])
            humidity = np.array(weather["humidity"])
            solar_radiation = np.array(weather["solar_radiation"])
            evapotranspiration = np.array(weather["evapotranspiration"])

            soil_moisture = SoilSimulator.compute_soil_moisture(soil, rainfall, evapotranspiration)

            stress_daily = stress_engine.generate_stress(
                days=max_days,
                soil_moisture=soil_moisture,
                temperature=temperature,
                rainfall=rainfall,
                water_requirement=params.water_requirement,
                stress_tolerance=params.stress_tolerance,
                stress_severity=self.stress_severity,
            )
            stress_truth = WaterStressEngine.compute_ground_truth_stress(stress_daily)

            ndvi_clean = CropModels.compute_ndvi(crop, variety, max_days, stress_daily, rng=self.rng)
            ndmi_clean = CropModels.compute_ndmi(
                crop, variety, max_days, ndvi_clean, stress_daily,
                SoilSimulator.get_properties(soil).water_holding_capacity, rng=self.rng,
            )

            ndvi_observed, ndmi_observed, gaps, obs_mask = satellite.simulate_overpass(
                ndvi_clean, ndmi_clean,
                revisit_interval=self.revisit_interval,
                cloud_probability=self.cloud_probability,
                noise_sigma=self.noise_sigma,
            )

            stages = GrowthStageGenerator.generate_stages(crop, duration, max_days)
            stage_indices = GrowthStageGenerator.get_stage_indices(stages, max_days)

            gap_list = [[int(g[0]), int(g[1])] for g in gaps]

            plot = PlotData(
                plot_id=i,
                coordinates={"lat": float(round(lat, 4)), "lng": float(round(lng, 4))},
                crop=crop,
                variety=variety,
                soil=soil,
                planting_date=planting_date.strftime("%Y-%m-%d"),
                duration=duration,
                days=max_days,
                ndvi_clean=[float(round(v, 6)) for v in ndvi_clean],
                ndvi_observed=[v if not np.isnan(v) else None for v in ndvi_observed],
                ndmi_clean=[float(round(v, 6)) for v in ndmi_clean],
                ndmi_observed=[v if not np.isnan(v) else None for v in ndmi_observed],
                rainfall=[float(round(v, 4)) for v in rainfall],
                temperature=[float(round(v, 2)) for v in temperature],
                humidity=[float(round(v, 2)) for v in humidity],
                solar_radiation=[float(round(v, 2)) for v in solar_radiation],
                evapotranspiration=[float(round(v, 4)) for v in evapotranspiration],
                soil_moisture=[float(round(v, 4)) for v in soil_moisture],
                stress_daily=[float(round(v, 6)) for v in stress_daily],
                stress_truth=[float(round(v, 6)) for v in stress_truth],
                growth_stages={
                    name: {"start_day": s.start_day, "end_day": s.end_day, "name": s.name}
                    for name, s in stages.items()
                },
                stage_indices=[int(v) for v in stage_indices],
                gaps=gap_list,
                obs_mask=[bool(v) for v in obs_mask],
            )
            plots.append(plot)

        season = SeasonData(
            season_id=f"season_{self.random_seed}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            created_at=datetime.now().isoformat(),
            num_plots=self.num_plots,
            config={
                "random_seed": self.random_seed,
                "noise_sigma": self.noise_sigma,
                "cloud_probability": self.cloud_probability,
                "stress_severity": self.stress_severity,
                "revisit_interval": self.revisit_interval,
                "weather_intensity": self.weather_intensity,
            },
            plots=[asdict(p) for p in plots],
        )

        return season

    def save_season(self, season: SeasonData, output_dir: str = "output") -> str:
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, f"{season.season_id}.json")
        with open(path, "w") as f:
            json.dump(asdict(season), f, indent=2)
        return path

    @classmethod
    def load_season(cls, path: str) -> SeasonData:
        with open(path, "r") as f:
            data = json.load(f)
        return SeasonData(**data)
