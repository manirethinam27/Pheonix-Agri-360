import numpy as np
from typing import Tuple, Optional


class WeatherGenerator:
    def __init__(self, rng: Optional[np.random.Generator] = None):
        self.rng = rng if rng is not None else np.random.default_rng()

    def generate(
        self,
        days: int,
        season_intensity: float = 1.0,
        stress_severity: float = 0.3,
    ) -> dict:
        t = np.arange(days)

        rainfall_base = 3.0 + 8.0 * np.sin(np.pi * t / (days * 0.6))
        rainfall_base = np.maximum(rainfall_base, 0.5)
        rainfall_base = rainfall_base * season_intensity

        cluster_centers = self.rng.integers(0, days, size=int(days * 0.08))
        for center in cluster_centers:
            width = self.rng.integers(3, 8)
            intensity = self.rng.uniform(1.5, 4.0) * season_intensity
            for d in range(max(0, center - width), min(days, center + width + 1)):
                dist = abs(d - center) / width
                rainfall_base[d] += intensity * (1.0 - dist) * 10.0

        rainfall_noise = self.rng.normal(0, 1.0, days)
        rainfall = np.maximum(rainfall_base + rainfall_noise, 0.0)

        temp_base = 28.0 + 8.0 * np.sin(np.pi * t / days - 0.5)
        temp_daily = self.rng.normal(0, 2.0, days)
        temperature = temp_base + temp_daily
        temperature = np.clip(temperature, 10.0, 45.0)

        humidity_base = 60.0 + 20.0 * np.sin(np.pi * t / (days * 0.7))
        humidity_daily = self.rng.normal(0, 5.0, days)
        humidity = np.clip(humidity_base + humidity_daily, 20.0, 100.0)

        solar_base = 250.0 + 150.0 * np.sin(np.pi * t / days)
        solar_daily = self.rng.normal(0, 20.0, days)
        solar_radiation = np.maximum(solar_base + solar_daily, 50.0)

        et_base = 0.5 + 4.0 * (temperature / 40.0) * (humidity / 100.0)
        et_daily = self.rng.normal(0, 0.2, days)
        evapotranspiration = np.maximum(et_base + et_daily, 0.1)

        if stress_severity > 0:
            drought_periods = int(stress_severity * 3) + 1
            for _ in range(drought_periods):
                drought_start = self.rng.integers(int(days * 0.1), int(days * 0.8))
                drought_dur = self.rng.integers(10, 25)
                drought_sev = self.rng.uniform(0.3, 0.9) * stress_severity
                for d in range(drought_start, min(days, drought_start + drought_dur)):
                    rainfall[d] *= max(0.1, 1.0 - drought_sev * 0.8)
                    temperature[d] += drought_sev * 4.0
                    humidity[d] *= max(0.3, 1.0 - drought_sev * 0.5)
                    evapotranspiration[d] *= 1.0 + drought_sev * 0.6

        return {
            "rainfall": rainfall.tolist(),
            "temperature": temperature.tolist(),
            "humidity": humidity.tolist(),
            "solar_radiation": solar_radiation.tolist(),
            "evapotranspiration": evapotranspiration.tolist(),
        }
