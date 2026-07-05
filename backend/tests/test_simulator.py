import sys
import os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from simulator.crop_models import CropModels
from simulator.weather import WeatherGenerator
from simulator.soil import SoilSimulator
from simulator.stress import WaterStressEngine
from simulator.noise import NoiseModel
from simulator.cloud_gap import CloudGapGenerator
from simulator.satellite import SatelliteSimulator
from simulator.growth_stage import GrowthStageGenerator
from simulator.generator import DatasetGenerator


def test_crop_models():
    for crop in ["Rice", "Wheat", "Cotton", "Sugarcane"]:
        params = CropModels.get_params(crop)
        assert params.name == crop
        assert params.typical_duration > 0
        assert params.peak_ndvi > 0
        assert params.growth_rate > 0


def test_ndvi_generation():
    ndvi = CropModels.compute_ndvi("Wheat", "Medium", 120)
    assert len(ndvi) == 120
    assert np.all(ndvi >= 0)
    assert np.all(ndvi <= 1)
    assert np.max(ndvi) > 0.3


def test_ndmi_generation():
    ndvi = CropModels.compute_ndvi("Rice", "Early", 150)
    ndmi = CropModels.compute_ndmi("Rice", "Early", 150, ndvi, soil_water_holding=0.5)
    assert len(ndmi) == 150
    assert np.all(ndmi >= -0.3)
    assert np.all(ndmi <= 0.6)


def test_weather():
    gen = WeatherGenerator()
    weather = gen.generate(100)
    assert len(weather["rainfall"]) == 100
    assert len(weather["temperature"]) == 100
    assert len(weather["humidity"]) == 100
    assert np.all(np.array(weather["temperature"]) >= 10)
    assert np.all(np.array(weather["temperature"]) <= 45)


def test_soil():
    moisture = SoilSimulator.compute_soil_moisture("Loamy", np.ones(50) * 5, np.ones(50) * 2)
    assert len(moisture) == 50
    assert np.all(moisture >= 0)
    assert np.all(moisture <= 1)


def test_stress():
    engine = WaterStressEngine()
    days = 100
    stress = engine.generate_stress(
        days, np.ones(days) * 0.5, np.ones(days) * 30,
        np.ones(days) * 5, 600, 0.5, 0.3,
    )
    assert len(stress) == days
    assert np.all(stress >= 0)
    assert np.all(stress <= 1)


def test_noise():
    model = NoiseModel(sigma=0.05)
    data = np.ones(100)
    noisy = model.apply_noise(data)
    assert len(noisy) == 100
    assert not np.allclose(data, noisy)


def test_cloud_gaps():
    gen = CloudGapGenerator(cloud_probability=0.5, revisit_interval=5)
    mask, gaps = gen.generate_observation_mask(100)
    assert len(mask) == 100


def test_growth_stages():
    stages = GrowthStageGenerator.generate_stages("Wheat", 120, 200)
    assert len(stages) == 7
    assert "Sowing" in stages
    assert "Harvest" in stages
    assert stages["Sowing"].start_day == 0


def test_dataset_generation():
    gen = DatasetGenerator(num_plots=10, random_seed=42)
    season = gen.generate_season()
    assert season.num_plots == 10
    assert len(season.plots) == 10
    assert season.plots[0]["crop"] in ["Rice", "Wheat", "Cotton", "Sugarcane"]


def test_crop_duration():
    assert CropModels.get_duration("Rice", "Early") < CropModels.get_duration("Rice", "Late")


def test_stress_with_stress():
    ndvi_no_stress = CropModels.compute_ndvi("Wheat", "Medium", 120)
    stress_arr = np.ones(120) * 0.8
    ndvi_with_stress = CropModels.compute_ndvi("Wheat", "Medium", 120, stress_daily=stress_arr)
    assert np.mean(ndvi_with_stress) < np.mean(ndvi_no_stress)


if __name__ == "__main__":
    test_crop_models()
    test_ndvi_generation()
    test_ndmi_generation()
    test_weather()
    test_soil()
    test_stress()
    test_noise()
    test_cloud_gaps()
    test_growth_stages()
    test_dataset_generation()
    test_crop_duration()
    test_stress_with_stress()
    print("All tests passed!")
