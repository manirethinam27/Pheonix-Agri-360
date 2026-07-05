from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class SimulateRequest(BaseModel):
    num_plots: int = Field(default=100, ge=10, le=5000)
    random_seed: int = Field(default=42, ge=0)
    noise_sigma: float = Field(default=0.02, ge=0.001, le=0.2)
    cloud_probability: float = Field(default=0.3, ge=0.0, le=1.0)
    stress_severity: float = Field(default=0.6, ge=0.0, le=1.0)
    revisit_interval: int = Field(default=5, ge=1, le=30)
    weather_intensity: float = Field(default=1.0, ge=0.1, le=3.0)


class ClassifyRequest(BaseModel):
    plot_ids: Optional[List[int]] = None


class StageRequest(BaseModel):
    plot_ids: Optional[List[int]] = None


class AdvisoryRequest(BaseModel):
    plot_ids: Optional[List[int]] = None


class PlotResponse(BaseModel):
    plot_id: int
    crop: str
    variety: str
    soil: str
    coordinates: Dict[str, float]
    planting_date: str
    duration: int
    ndvi_observed: List[Optional[float]]
    ndmi_observed: List[Optional[float]]
    ndvi_clean: List[float]
    ndmi_clean: List[float]
    rainfall: List[float]
    temperature: List[float]
    humidity: List[float]
    solar_radiation: List[float]
    evapotranspiration: List[float]
    soil_moisture: List[float]
    stress_daily: List[float]
    growth_stages: Dict[str, Any]
    gaps: List[List[int]]
    obs_mask: List[bool]


class SeasonResponse(BaseModel):
    season_id: str
    created_at: str
    num_plots: int
    config: Dict[str, Any]
    summary: Dict[str, Any]


class MetricsResponse(BaseModel):
    crop_metrics: Dict[str, Any]
    stage_metrics: Dict[str, Any]
    advisory_metrics: Dict[str, Any]
    config: Dict[str, Any]
    noise_robustness: List[Dict[str, float]]
    cloud_robustness: List[Dict[str, float]]
