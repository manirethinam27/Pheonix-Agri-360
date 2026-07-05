import { useMetrics } from "../hooks/useSimulator";
import { motion } from "framer-motion";
import { ConfusionMatrix, SimpleBarChart, TimeSeriesChart } from "../components/Charts";

export default function MetricsPage() {
  const { data: metrics, isLoading, refetch } = useMetrics();

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Evaluation Metrics</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            Comprehensive model evaluation and robustness testing
          </p>
        </div>
        <button
          onClick={() => refetch()}
          disabled={isLoading}
          className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg text-sm transition-colors disabled:opacity-50"
        >
          {isLoading ? "Loading..." : "Refresh Metrics"}
        </button>
      </div>

      {isLoading && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      )}

      {metrics && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Crop Classification Metrics</h3>
              <ConfusionMatrix matrix={metrics.crop_metrics.confusion_matrix} labels={metrics.crop_metrics.labels} />
              <div className="mt-4 grid grid-cols-3 gap-2 text-center text-sm">
                <div>
                  <p className="text-gray-500">Accuracy</p>
                  <p className="text-lg font-bold text-primary-600">{(metrics.crop_metrics.accuracy * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Precision</p>
                  <p className="text-lg font-bold text-blue-600">{(metrics.crop_metrics.precision * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">F1</p>
                  <p className="text-lg font-bold text-purple-600">{(metrics.crop_metrics.f1 * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Growth Stage Metrics</h3>
              <ConfusionMatrix matrix={metrics.stage_metrics.confusion_matrix} labels={metrics.stage_metrics.labels} />
              <div className="mt-4 grid grid-cols-3 gap-2 text-center text-sm">
                <div>
                  <p className="text-gray-500">Accuracy</p>
                  <p className="text-lg font-bold text-primary-600">{(metrics.stage_metrics.accuracy * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Precision</p>
                  <p className="text-lg font-bold text-blue-600">{(metrics.stage_metrics.precision * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">F1</p>
                  <p className="text-lg font-bold text-purple-600">{(metrics.stage_metrics.f1 * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Noise Robustness</h3>
              <SimpleBarChart
                data={metrics.noise_robustness.map((n) => ({ label: `σ=${n.noise}`, value: n.accuracy * 100 }))}
                height={250}
              />
              <p className="text-xs text-gray-500 mt-2">
                Accuracy degrades as noise increases, demonstrating realistic sensor behavior
              </p>
            </div>

            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Cloud Robustness</h3>
              <SimpleBarChart
                data={metrics.cloud_robustness.map((c) => ({ label: `${(c.cloud_probability * 100).toFixed(0)}%`, value: c.accuracy * 100 }))}
                height={250}
              />
              <p className="text-xs text-gray-500 mt-2">
                Higher cloud probability reduces available observations, degrading classification
              </p>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
            <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Advisory Performance</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <p className="text-gray-500">Precision</p>
                <p className="text-xl font-bold text-primary-600">{(metrics.advisory_metrics.precision * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-gray-500">Recall</p>
                <p className="text-xl font-bold text-blue-600">{(metrics.advisory_metrics.recall * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-gray-500">F1 Score</p>
                <p className="text-xl font-bold text-purple-600">{(metrics.advisory_metrics.f1 * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-gray-500">False Alarms</p>
                <p className="text-xl font-bold text-red-600">{metrics.advisory_metrics.false_alarms}</p>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
