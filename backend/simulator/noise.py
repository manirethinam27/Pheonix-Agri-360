import numpy as np
from typing import Optional


class NoiseModel:
    def __init__(self, sigma: float = 0.02, rng: Optional[np.random.Generator] = None):
        self.sigma = sigma
        self.rng = rng if rng is not None else np.random.default_rng()

    def apply_noise(self, data: np.ndarray, sigma: Optional[float] = None) -> np.ndarray:
        sigma = sigma if sigma is not None else self.sigma
        noise = self.rng.normal(0, sigma, size=data.shape)
        return data + noise

    def set_sigma(self, sigma: float):
        self.sigma = max(0.001, min(sigma, 0.2))
