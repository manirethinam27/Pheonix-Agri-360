import { useQuery, useMutation } from "@tanstack/react-query";
import * as api from "../utils/api";
import type { SeasonConfig } from "../types";

export function useSimulate(config: SeasonConfig, enabled = false) {
  return useQuery({
    queryKey: ["simulate", config],
    queryFn: () => api.simulate(config),
    enabled,
    staleTime: 0,
  });
}

export function useClassify(plotIds?: number[]) {
  return useMutation({
    mutationFn: () => api.classify(plotIds),
  });
}

export function useStageEstimate(plotIds?: number[]) {
  return useMutation({
    mutationFn: () => api.estimateStage(plotIds),
  });
}

export function useAdvisory(plotIds?: number[]) {
  return useMutation({
    mutationFn: () => api.getAdvisory(plotIds),
  });
}

export function useMetrics() {
  return useQuery({
    queryKey: ["metrics"],
    queryFn: api.getMetrics,
    staleTime: 0,
  });
}

export function usePlots() {
  return useQuery({
    queryKey: ["plots"],
    queryFn: api.getPlots,
    staleTime: 0,
  });
}

export function usePlotDetail(plotId: number) {
  return useQuery({
    queryKey: ["plot", plotId],
    queryFn: () => api.getPlot(plotId),
    enabled: plotId > 0,
    staleTime: 0,
  });
}
