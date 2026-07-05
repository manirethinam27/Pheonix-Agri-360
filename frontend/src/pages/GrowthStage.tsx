import { useState } from "react";
import { motion } from "framer-motion";
import { useStageEstimate } from "../hooks/useSimulator";
import { ConfusionMatrix } from "../components/Charts";
import type { StageResponse } from "../types";

export default function GrowthStage() {
  const [result, setResult] = useState<StageResponse | null>(null);
  const stageMut = useStageEstimate();

  const handleEstimate = async () => {
    const res = await stageMut.mutateAsync();
    setResult(res);
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Growth Stage Estimation</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Estimate crop growth stages from observed NDVI/NDMI time series
        </p>
      </div>

      <div className="flex gap-3">
        <button
          onClick={handleEstimate}
          disabled={stageMut.isPending}
          className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium text-sm transition-colors disabled:opacity-50"
        >
          {stageMut.isPending ? "Estimating..." : "Estimate Growth Stages"}
        </button>
      </div>

      {stageMut.isPending && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      )}

      {result && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Stage Confusion Matrix</h3>
              <ConfusionMatrix matrix={result.metrics.confusion_matrix} labels={result.metrics.labels} />
            </div>

            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Performance</h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-500">Accuracy</p>
                  <p className="text-2xl font-bold text-primary-600">{(result.accuracy * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Precision</p>
                  <p className="text-2xl font-bold text-blue-600">{(result.metrics.precision * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Recall</p>
                  <p className="text-2xl font-bold text-teal-600">{(result.metrics.recall * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">F1 Score</p>
                  <p className="text-2xl font-bold text-purple-600">{(result.metrics.f1 * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
            <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Stage Predictions</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <th className="text-left p-2 font-medium text-gray-500">Plot ID</th>
                    <th className="text-left p-2 font-medium text-gray-500">Actual Stage</th>
                    <th className="text-left p-2 font-medium text-gray-500">Predicted Stage</th>
                    <th className="text-right p-2 font-medium text-gray-500">Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {result.predictions.slice(0, 20).map((p) => (
                    <tr key={p.plot_id} className="border-b border-gray-100 dark:border-gray-800">
                      <td className="p-2 font-mono">{p.plot_id}</td>
                      <td className="p-2">{p.actual}</td>
                      <td className="p-2">{p.predicted}</td>
                      <td className="p-2 text-right font-mono">{(p.confidence * 100).toFixed(1)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}
