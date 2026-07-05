import numpy as np
from typing import Optional, List, Tuple


class SatelliteSimulator:
    def __init__(self, rng: Optional[np.random.Generator] = None):
        self.rng = rng if rng is not None else np.random.default_rng()

    def simulate_overpass(
        self,
        ndvi_clean: np.ndarray,
        ndmi_clean: np.ndarray,
        revisit_interval: int = 5,
        cloud_probability: float = 0.3,
        noise_sigma: float = 0.02,
    ) -> Tuple[np.ndarray, np.ndarray, List[Tuple[int, int]], np.ndarray]:
        from .noise import NoiseModel
        from .cloud_gap import CloudGapGenerator

        days = len(ndvi_clean)

        cloud_gen = CloudGapGenerator(
            cloud_probability=cloud_probability,
            revisit_interval=revisit_interval,
            rng=self.rng,
        )
        obs_mask, gaps = cloud_gen.generate_observation_mask(days)

        noise_model = NoiseModel(sigma=noise_sigma, rng=self.rng)
        ndvi_noisy = noise_model.apply_noise(ndvi_clean)
        ndmi_noisy = noise_model.apply_noise(ndmi_clean)

        ndvi_observed = ndvi_clean.copy()
        ndmi_observed = ndmi_clean.copy()
        ndvi_observed[~obs_mask] = np.nan
        ndmi_observed[~obs_mask] = np.nan

        ndvi_observed[obs_mask] = ndvi_noisy[obs_mask]
        ndmi_observed[obs_mask] = ndmi_noisy[obs_mask]

        return ndvi_observed, ndmi_observed, gaps, obs_mask
