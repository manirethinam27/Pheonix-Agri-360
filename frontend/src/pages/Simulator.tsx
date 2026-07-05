import { useState } from "react";
import { motion } from "framer-motion";
import { useSimulate, usePlots } from "../hooks/useSimulator";
import { TimeSeriesChart, SimplePieChart } from "../components/Charts";
import StatCard from "../components/StatCard";
import { downloadDataset } from "../utils/api";
import type { SeasonConfig } from "../types";

export default function SimulatorPage() {
  const [config, setConfig] = useState<SeasonConfig>({
    num_plots: 100,
    random_seed: 42,
    noise_sigma: 0.02,
    cloud_probability: 0.3,
    stress_severity: 0.3,
    revisit_interval: 5,
    weather_intensity: 1.0,
  });
  const [shouldSim, setShouldSim] = useState(false);

  const { data: seasonData, isLoading, refetch } = useSimulate(config, shouldSim);
  const { data: plotsData } = usePlots();

  const handleGenerate = () => {
    setShouldSim(true);
    refetch();
  };

  const handleDownload = async () => {
    try {
      const blob = await downloadDataset();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "agrisense_dataset.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert("Failed to download dataset. Generate a season first.");
    }
  };

  const firstPlot = plotsData?.plots?.[0];
  const ndviData = firstPlot
    ? Array.from({ length: firstPlot.total_days }, (_, i) => ({
        day: i,
        ndvi: firstPlot.current_ndvi,
      }))
    : [];

  const cropDist = seasonData?.summary?.crop_distribution
    ? Object.entries(seasonData.summary.crop_distribution).map(([name, value]) => ({ name, value }))
    : [];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Digital Twin Simulator</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Configure and generate synthetic agricultural seasons
        </p>
      </div>

      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-6">
        <h2 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">Simulator Controls</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Number of Plots</label>
            <input
              type="number" min={10} max={5000} step={10}
              value={config.num_plots || 100}
              onChange={(e) => setConfig({ ...config, num_plots: parseInt(e.target.value) || 100 })}
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Random Seed</label>
            <input
              type="number" min={0}
              value={config.random_seed}
              onChange={(e) => setConfig({ ...config, random_seed: parseInt(e.target.value) || 0 })}
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Noise Sigma: {config.noise_sigma}
            </label>
            <input
              type="range" min={0.01} max={0.2} step={0.01}
              value={config.noise_sigma}
              onChange={(e) => setConfig({ ...config, noise_sigma: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Cloud Probability: {config.cloud_probability}
            </label>
            <input
              type="range" min={0} max={1} step={0.05}
              value={config.cloud_probability}
              onChange={(e) => setConfig({ ...config, cloud_probability: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Stress Severity: {config.stress_severity}
            </label>
            <input
              type="range" min={0} max={1} step={0.05}
              value={config.stress_severity}
              onChange={(e) => setConfig({ ...config, stress_severity: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Weather Intensity: {config.weather_intensity}
            </label>
            <input
              type="range" min={0.1} max={3} step={0.1}
              value={config.weather_intensity}
              onChange={(e) => setConfig({ ...config, weather_intensity: parseFloat(e.target.value) })}
              className="w-full"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Revisit Interval (days)</label>
            <select
              value={config.revisit_interval}
              onChange={(e) => setConfig({ ...config, revisit_interval: parseInt(e.target.value) })}
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-sm"
            >
              <option value={5}>5 days</option>
              <option value={8}>8 days</option>
              <option value={10}>10 days</option>
              <option value={16}>16 days</option>
            </select>
          </div>
        </div>

        <div className="flex gap-3 mt-6">
          <button
            onClick={handleGenerate}
            disabled={isLoading}
            className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium text-sm transition-colors disabled:opacity-50"
          >
            {isLoading ? "Generating..." : "Generate New Season"}
          </button>
          <button
            onClick={handleDownload}
            className="px-6 py-2.5 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-lg font-medium text-sm transition-colors"
          >
            Export Dataset
          </button>
        </div>
      </div>

      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      )}

      {seasonData && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard title="Season ID" value={seasonData.season_id.slice(0, 20) + "..."} color="primary" />
            <StatCard title="Total Plots" value={seasonData.num_plots} color="blue" />
            <StatCard title="Average NDVI" value={seasonData.summary.avg_ndvi.toFixed(4)} color="teal" />
            <StatCard title="Plots Under Stress" value={seasonData.summary.plots_under_stress} color="red" />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <SimplePieChart data={cropDist} title="Crop Distribution" />
            </div>
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Configuration Used</h3>
              <div className="space-y-2 text-sm">
                {Object.entries(seasonData.config).map(([k, v]) => (
                  <div key={k} className="flex justify-between">
                    <span className="text-gray-500">{k.replace(/_/g, " ")}</span>
                    <span className="font-mono">{typeof v === "number" ? v.toFixed(4) : String(v)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
