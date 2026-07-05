from dataclasses import dataclass
from typing import List, Dict, Optional
import numpy as np


@dataclass
class StageInfo:
    name: str
    start_day: int
    end_day: int
    fraction: float


STAGES = [
    "Sowing",
    "Emergence",
    "Vegetative",
    "Flowering",
    "Grain Filling",
    "Maturity",
    "Harvest",
]


class GrowthStageGenerator:
    STAGE_FRACTIONS = {
        "Rice": [0.02, 0.06, 0.30, 0.15, 0.22, 0.20, 0.05],
        "Wheat": [0.02, 0.05, 0.32, 0.12, 0.24, 0.20, 0.05],
        "Cotton": [0.02, 0.04, 0.35, 0.18, 0.20, 0.17, 0.04],
        "Sugarcane": [0.02, 0.03, 0.40, 0.10, 0.20, 0.22, 0.03],
    }

    @classmethod
    def generate_stages(cls, crop_name: str, duration: int, days: int) -> Dict[str, StageInfo]:
        fractions = cls.STAGE_FRACTIONS.get(crop_name, cls.STAGE_FRACTIONS["Wheat"])
        stages: Dict[str, StageInfo] = {}
        current_day = 0

        for i, (stage_name, fraction) in enumerate(zip(STAGES, fractions)):
            stage_days = max(1, int(duration * fraction))
            start = current_day
            end = min(days, current_day + stage_days)
            stages[stage_name] = StageInfo(
                name=stage_name,
                start_day=start,
                end_day=end,
                fraction=fraction,
            )
            current_day = end

        return stages

    @classmethod
    def get_stage_at_day(cls, stages: Dict[str, StageInfo], day: int) -> str:
        for stage_name, info in stages.items():
            if info.start_day <= day < info.end_day:
                return stage_name
        return STAGES[-1]

    @classmethod
    def get_stage_array(cls, stages: Dict[str, StageInfo], days: int) -> np.ndarray:
        arr = np.empty(days, dtype=object)
        for d in range(days):
            arr[d] = cls.get_stage_at_day(stages, d)
        return arr

    @classmethod
    def stage_to_int(cls, stage_name: str) -> int:
        return STAGES.index(stage_name) if stage_name in STAGES else len(STAGES) - 1

    @classmethod
    def int_to_stage(cls, idx: int) -> str:
        return STAGES[min(idx, len(STAGES) - 1)]

    @classmethod
    def get_stage_indices(cls, stages: Dict[str, StageInfo], days: int) -> np.ndarray:
        arr = np.zeros(days, dtype=int)
        for d in range(days):
            arr[d] = cls.stage_to_int(cls.get_stage_at_day(stages, d))
        return arr
