import numpy as np
from typing import Optional


class WaterStressEngine:
    def __init__(self, rng: Optional[np.random.Generator] = None):
        self.rng = rng if rng is not None else np.random.default_rng()

    def generate_stress(
        self,
        days: int,
        soil_moisture: np.ndarray,
        temperature: np.ndarray,
        rainfall: np.ndarray,
        water_requirement: float,
        stress_tolerance: float,
        stress_severity: float = 0.3,
    ) -> np.ndarray:
        moisture_deficit = np.clip(1.0 - soil_moisture / 0.5, 0.0, 1.0)
        temp_stress = np.clip((temperature - 35.0) / 15.0, 0.0, 1.0)
        drought_stress = np.clip(1.0 - rainfall / (water_requirement / days * 2.0), 0.0, 1.0)

        stress = (
            0.5 * moisture_deficit
            + 0.2 * temp_stress
            + 0.3 * drought_stress
        )
        stress = stress * (1.0 + (1.0 - stress_tolerance))
        stress = np.clip(stress, 0.0, 1.0)

        if stress_severity > 0:
            num_events = max(1, int(stress_severity * 4))
            for _ in range(num_events):
                event_start = self.rng.integers(int(days * 0.1), max(int(days * 0.1) + 1, days - 30))
                event_dur = self.rng.integers(5, 20)
                event_sev = self.rng.uniform(0.3, 0.9)
                ramp = np.ones(event_dur)
                ramp[:3] = np.linspace(0.2, 1.0, 3)
                ramp[-3:] = np.linspace(1.0, 0.3, 3)
                for d in range(event_start, min(days, event_start + event_dur)):
                    idx = d - event_start
                    stress[d] = max(stress[d], event_sev * ramp[idx])

        stress = np.clip(stress, 0.0, 1.0)
        return stress

    @staticmethod
    def compute_ground_truth_stress(stress_daily: np.ndarray, threshold: float = 0.4) -> np.ndarray:
        return (stress_daily > threshold).astype(float)
