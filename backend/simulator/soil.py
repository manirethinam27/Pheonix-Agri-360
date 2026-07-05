from dataclasses import dataclass
from typing import Dict, Optional
import numpy as np


@dataclass
class SoilProperties:
    name: str
    water_holding_capacity: float
    drainage: float
    infiltration: float
    evaporation_rate: float


class SoilSimulator:
    SOIL_TYPES: Dict[str, SoilProperties] = {
        "Clay": SoilProperties(
            name="Clay",
            water_holding_capacity=0.7,
            drainage=0.15,
            infiltration=0.05,
            evaporation_rate=0.3,
        ),
        "Loamy": SoilProperties(
            name="Loamy",
            water_holding_capacity=0.5,
            drainage=0.4,
            infiltration=0.3,
            evaporation_rate=0.5,
        ),
        "Sandy": SoilProperties(
            name="Sandy",
            water_holding_capacity=0.25,
            drainage=0.7,
            infiltration=0.6,
            evaporation_rate=0.7,
        ),
        "Black": SoilProperties(
            name="Black",
            water_holding_capacity=0.65,
            drainage=0.25,
            infiltration=0.15,
            evaporation_rate=0.35,
        ),
    }

    @classmethod
    def get_properties(cls, soil_name: str) -> SoilProperties:
        if soil_name not in cls.SOIL_TYPES:
            raise ValueError(f"Unknown soil: {soil_name}. Supported: {list(cls.SOIL_TYPES.keys())}")
        return cls.SOIL_TYPES[soil_name]

    @classmethod
    def compute_soil_moisture(
        cls,
        soil_name: str,
        rainfall: np.ndarray,
        evapotranspiration: np.ndarray,
        initial_moisture: float = 0.5,
    ) -> np.ndarray:
        props = cls.get_properties(soil_name)
        days = len(rainfall)
        moisture = np.zeros(days)
        current = initial_moisture
        SCALE = 100.0

        for d in range(days):
            rain_mm = rainfall[d] * props.infiltration
            max_storage_mm = max(0.0, (props.water_holding_capacity - current) * SCALE)
            actual_infiltration_mm = min(rain_mm, max_storage_mm)
            current += actual_infiltration_mm / SCALE

            current -= evapotranspiration[d] * props.evaporation_rate / SCALE
            current -= props.drainage * current * 0.1
            current = np.clip(current, 0.0, 1.0)
            moisture[d] = current

        return moisture
