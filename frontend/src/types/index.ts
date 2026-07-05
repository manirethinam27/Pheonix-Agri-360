export interface PlotSummary {
  plot_id: number;
  crop: string;
  variety: string;
  soil: string;
  coordinates: { lat: number; lng: number };
  planting_date: string;
  duration: number;
  current_ndvi: number;
  max_ndvi: number;
  stress_level: number;
  num_obs: number;
  total_days: number;
}

export interface SeasonConfig {
  num_plots?: number;
  random_seed: number;
  noise_sigma: number;
  cloud_probability: number;
  stress_severity: number;
  revisit_interval: number;
  weather_intensity: number;
}

export interface SeasonSummary {
  crop_distribution: Record<string, number>;
  avg_ndvi: number;
  avg_ndmi: number;
  plots_under_stress: number;
  total_plots: number;
}

export interface SimulateResponse {
  status: string;
  season_id: string;
  created_at: string;
  num_plots: number;
  config: SeasonConfig;
  summary: SeasonSummary;
}

export interface PlotDetail {
  plot_id: number;
  crop: string;
  variety: string;
  soil: string;
  coordinates: { lat: number; lng: number };
  planting_date: string;
  duration: number;
  days: number;
  ndvi_clean: number[];
  ndvi_observed: (number | null)[];
  ndmi_clean: number[];
  ndmi_observed: (number | null)[];
  rainfall: number[];
  temperature: number[];
  humidity: number[];
  solar_radiation: number[];
  evapotranspiration: number[];
  soil_moisture: number[];
  stress_daily: number[];
  stress_truth: number[];
  growth_stages: Record<string, { start_day: number; end_day: number; name: string }>;
  stage_indices: number[];
  gaps: number[][];
  obs_mask: boolean[];
}

export interface Prediction {
  plot_id: number;
  predicted: string;
  confidence: number;
  actual: string;
}

export interface ClassifyResponse {
  predictions: Prediction[];
  metrics: MetricsData;
  feature_importance: FeatureImportance[];
  train_accuracy: number;
}

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export interface StageResponse {
  predictions: Prediction[];
  metrics: MetricsData;
  accuracy: number;
}

export interface AdvisoryResponse {
  advisories: Advisory[];
  metrics: AdvisoryMetrics;
}

export interface Advisory {
  plot_id: number;
  level: string;
  score: number;
  action: string;
  alert: boolean;
  details: Record<string, unknown>;
}

export interface AdvisoryMetrics {
  true_positives: number;
  false_positives: number;
  false_negatives: number;
  true_negatives: number;
  false_alarms: number;
  miss_rate: number;
  precision: number;
  recall: number;
  f1: number;
  accuracy: number;
}

export interface MetricsData {
  confusion_matrix: number[][];
  labels: string[];
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  precision_per_class: number[];
  recall_per_class: number[];
  f1_per_class: number[];
  roc: { fpr: number[][]; tpr: number[][]; auc: number[] } | null;
}

export interface AllMetrics {
  crop_metrics: MetricsData;
  stage_metrics: MetricsData;
  advisory_metrics: AdvisoryMetrics;
  config: SeasonConfig;
  noise_robustness: { noise: number; accuracy: number }[];
  cloud_robustness: { cloud_probability: number; accuracy: number }[];
}
