import { motion } from "framer-motion";
import { usePlots, useMetrics } from "../hooks/useSimulator";
import StatCard from "../components/StatCard";
import { SimplePieChart, ConfusionMatrix } from "../components/Charts";

export default function Dashboard() {
  const { data: plotsData, isLoading: plotsLoading } = usePlots();
  const { data: metricsData } = useMetrics();

  const cropDistribution = plotsData?.plots
    ? Object.entries(
        plotsData.plots.reduce((acc: Record<string, number>, p) => {
          acc[p.crop] = (acc[p.crop] || 0) + 1;
          return acc;
        }, {})
      ).map(([name, value]) => ({ name, value }))
    : [];

  const totalPlots = plotsData?.total || 0;
  const avgNdvi = plotsData?.plots?.length
    ? plotsData.plots.reduce((s, p) => s + p.current_ndvi, 0) / plotsData.plots.length
    : 0;
  const avgNdmi = plotsData?.plots?.length
    ? plotsData.plots.reduce((s, p) => s + (p.max_ndvi * 0.5), 0) / plotsData.plots.length
    : 0;
  const stressCount = plotsData?.plots?.filter(p => p.stress_level > 0.5).length || 0;
  const config = metricsData?.config;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Overview of simulated agricultural plots
        </p>
      </div>

      {plotsLoading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard
              title="Total Plots"
              value={totalPlots}
              subtitle="Simulated agricultural plots"
              color="primary"
              delay={0}
            />
            <StatCard
              title="Average NDVI"
              value={avgNdvi.toFixed(4)}
              subtitle="Normalized Difference Vegetation Index"
              color="blue"
              delay={0.1}
            />
            <StatCard
              title="Average NDMI"
              value={avgNdmi.toFixed(4)}
              subtitle="Normalized Difference Moisture Index"
              color="teal"
              delay={0.2}
            />
            <StatCard
              title="Detected Stress"
              value={stressCount}
              subtitle="Plots under water stress"
              color="red"
              delay={0.3}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
              className="lg:col-span-2 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4"
            >
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Crop Distribution</h3>
              <SimplePieChart data={cropDistribution} height={300} />
            </motion.div>

            {config && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4"
              >
                <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Season Config</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Noise Sigma</span>
                    <span className="font-mono">{config.noise_sigma}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Cloud Probability</span>
                    <span className="font-mono">{config.cloud_probability}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Revisit Interval</span>
                    <span className="font-mono">{config.revisit_interval}d</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Stress Severity</span>
                    <span className="font-mono">{config.stress_severity}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Random Seed</span>
                    <span className="font-mono">{config.random_seed}</span>
                  </div>
                </div>
              </motion.div>
            )}
          </div>

          {metricsData && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6 }}
              className="grid grid-cols-1 lg:grid-cols-2 gap-6"
            >
              <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
                <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                  Crop Classification - Confusion Matrix
                </h3>
                <ConfusionMatrix
                  matrix={metricsData.crop_metrics.confusion_matrix}
                  labels={metricsData.crop_metrics.labels}
                />
                <div className="mt-3 grid grid-cols-3 gap-2 text-center text-xs">
                  <div>
                    <p className="text-gray-500">Accuracy</p>
                    <p className="font-bold text-primary-600">{(metricsData.crop_metrics.accuracy * 100).toFixed(1)}%</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Precision</p>
                    <p className="font-bold text-blue-600">{(metricsData.crop_metrics.precision * 100).toFixed(1)}%</p>
                  </div>
                  <div>
                    <p className="text-gray-500">F1 Score</p>
                    <p className="font-bold text-purple-600">{(metricsData.crop_metrics.f1 * 100).toFixed(1)}%</p>
                  </div>
                </div>
              </div>

              <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
                <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                  Advisory Performance
                </h3>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-gray-500">Precision</p>
                    <p className="text-xl font-bold text-primary-600">
                      {(metricsData.advisory_metrics.precision * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500">Recall</p>
                    <p className="text-xl font-bold text-blue-600">
                      {(metricsData.advisory_metrics.recall * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500">F1 Score</p>
                    <p className="text-xl font-bold text-purple-600">
                      {(metricsData.advisory_metrics.f1 * 100).toFixed(1)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500">False Alarms</p>
                    <p className="text-xl font-bold text-red-600">{metricsData.advisory_metrics.false_alarms}</p>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {plotsData && plotsData.plots.length > 0 && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.7 }}
              className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4"
            >
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Recent Plots</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b border-gray-200 dark:border-gray-700">
                      <th className="text-left p-2 font-medium text-gray-500">ID</th>
                      <th className="text-left p-2 font-medium text-gray-500">Crop</th>
                      <th className="text-left p-2 font-medium text-gray-500">Soil</th>
                      <th className="text-right p-2 font-medium text-gray-500">Current NDVI</th>
                      <th className="text-right p-2 font-medium text-gray-500">Max NDVI</th>
                      <th className="text-right p-2 font-medium text-gray-500">Stress</th>
                      <th className="text-right p-2 font-medium text-gray-500">Observations</th>
                    </tr>
                  </thead>
                  <tbody>
                    {plotsData.plots.slice(0, 10).map((p) => (
                      <tr key={p.plot_id} className="border-b border-gray-100 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800/50">
                        <td className="p-2 font-mono">{p.plot_id}</td>
                        <td className="p-2">{p.crop}</td>
                        <td className="p-2">{p.soil}</td>
                        <td className="p-2 text-right font-mono">{p.current_ndvi.toFixed(4)}</td>
                        <td className="p-2 text-right font-mono">{p.max_ndvi.toFixed(4)}</td>
                        <td className="p-2 text-right font-mono">{p.stress_level.toFixed(4)}</td>
                        <td className="p-2 text-right">{p.num_obs}/{p.total_days}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </motion.div>
          )}
        </>
      )}
    </motion.div>
  );
}
