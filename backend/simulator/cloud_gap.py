import numpy as np
from typing import Optional, List, Tuple


class CloudGapGenerator:
    def __init__(
        self,
        cloud_probability: float = 0.3,
        revisit_interval: int = 5,
        min_gap: int = 3,
        max_gap: int = 8,
        rng: Optional[np.random.Generator] = None,
    ):
        self.cloud_probability = cloud_probability
        self.revisit_interval = revisit_interval
        self.min_gap = min_gap
        self.max_gap = max_gap
        self.rng = rng if rng is not None else np.random.default_rng()

    def generate_observation_mask(self, days: int) -> Tuple[np.ndarray, List[Tuple[int, int]]]:
        observed = np.zeros(days, dtype=bool)
        gaps: List[Tuple[int, int]] = []

        revisit_days = list(range(0, days, self.revisit_interval))

        for d in revisit_days:
            if d >= days:
                break
            if self.rng.random() < self.cloud_probability:
                gap_dur = self.rng.integers(self.min_gap, self.max_gap + 1)
                cloud_start = d - self.rng.integers(0, gap_dur // 2 + 1)
                cloud_end = min(days, cloud_start + gap_dur)
                observed[cloud_start:cloud_end] = False
                gaps.append((int(cloud_start), int(cloud_end)))
            else:
                observed[d] = True

        for d in range(days):
            if d in revisit_days:
                continue
            if self.rng.random() < 0.02:
                observed[d] = True

        return observed, gaps

    def set_cloud_probability(self, prob: float):
        self.cloud_probability = np.clip(prob, 0.0, 1.0)

    def set_revisit_interval(self, interval: int):
        self.revisit_interval = max(1, interval)
