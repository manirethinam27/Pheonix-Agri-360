import axios from "axios";
import type {
  SimulateResponse,
  ClassifyResponse,
  StageResponse,
  AdvisoryResponse,
  AllMetrics,
  PlotSummary,
  PlotDetail,
} from "../types";

const API_BASE = "http://localhost:8000/api";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 300000,
});

export async function simulate(params: {
  num_plots?: number;
  random_seed?: number;
  noise_sigma?: number;
  cloud_probability?: number;
  stress_severity?: number;
  revisit_interval?: number;
  weather_intensity?: number;
}): Promise<SimulateResponse> {
  const res = await api.get("/simulate", { params });
  return res.data;
}

export async function classify(plot_ids?: number[]): Promise<ClassifyResponse> {
  const res = await api.post("/classify", { plot_ids });
  return res.data;
}

export async function estimateStage(plot_ids?: number[]): Promise<StageResponse> {
  const res = await api.post("/stage", { plot_ids });
  return res.data;
}

export async function getAdvisory(plot_ids?: number[]): Promise<AdvisoryResponse> {
  const res = await api.post("/advisory", { plot_ids });
  return res.data;
}

export async function getMetrics(): Promise<AllMetrics> {
  const res = await api.get("/metrics");
  return res.data;
}

export async function getPlots(): Promise<{ plots: PlotSummary[]; total: number }> {
  const res = await api.get("/plots");
  return res.data;
}

export async function getPlot(plotId: number): Promise<PlotDetail> {
  const res = await api.get(`/plot/${plotId}`);
  return res.data;
}

export async function downloadDataset(): Promise<Blob> {
  const res = await api.get("/download", { responseType: "blob" });
  return res.data;
}
