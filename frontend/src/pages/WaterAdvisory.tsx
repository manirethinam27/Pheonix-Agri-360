import { useState } from "react";
import { motion } from "framer-motion";
import { useAdvisory } from "../hooks/useSimulator";
import type { AdvisoryResponse } from "../types";

const levelColors: Record<string, string> = {
  "Adequate": "bg-green-100 dark:bg-green-900/20 text-green-800 dark:text-green-300 border-green-200 dark:border-green-800",
  "Monitor": "bg-blue-100 dark:bg-blue-900/20 text-blue-800 dark:text-blue-300 border-blue-200 dark:border-blue-800",
  "Irrigate within 5 days": "bg-yellow-100 dark:bg-yellow-900/20 text-yellow-800 dark:text-yellow-300 border-yellow-200 dark:border-yellow-800",
  "Irrigate within 3 days": "bg-orange-100 dark:bg-orange-900/20 text-orange-800 dark:text-orange-300 border-orange-200 dark:border-orange-800",
  "Immediate irrigation": "bg-red-100 dark:bg-red-900/20 text-red-800 dark:text-red-300 border-red-200 dark:border-red-800",
  "Critical stress": "bg-red-200 dark:bg-red-900/40 text-red-900 dark:text-red-200 border-red-300 dark:border-red-700",
};

export default function WaterAdvisory() {
  const [result, setResult] = useState<AdvisoryResponse | null>(null);
  const advisoryMut = useAdvisory();

  const handleRun = async () => {
    const res = await advisoryMut.mutateAsync();
    setResult(res);
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Water Advisory</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Growth-stage aware irrigation recommendations
        </p>
      </div>

      <div className="flex gap-3">
        <button
          onClick={handleRun}
          disabled={advisoryMut.isPending}
          className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium text-sm transition-colors disabled:opacity-50"
        >
          {advisoryMut.isPending ? "Generating..." : "Generate Water Advisories"}
        </button>
      </div>

      {advisoryMut.isPending && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      )}

      {result && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <p className="text-xs text-gray-500">Precision</p>
              <p className="text-2xl font-bold text-primary-600">{(result.metrics.precision * 100).toFixed(1)}%</p>
            </div>
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <p className="text-xs text-gray-500">Recall</p>
              <p className="text-2xl font-bold text-blue-600">{(result.metrics.recall * 100).toFixed(1)}%</p>
            </div>
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <p className="text-xs text-gray-500">F1 Score</p>
              <p className="text-2xl font-bold text-purple-600">{(result.metrics.f1 * 100).toFixed(1)}%</p>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Advisory Metrics</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">True Positives</span>
                  <span className="font-mono text-green-600">{result.metrics.true_positives}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">False Positives (False Alarms)</span>
                  <span className="font-mono text-red-600">{result.metrics.false_positives}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">False Negatives (Missed)</span>
                  <span className="font-mono text-red-600">{result.metrics.false_negatives}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">True Negatives</span>
                  <span className="font-mono text-green-600">{result.metrics.true_negatives}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Miss Rate</span>
                  <span className="font-mono">{(result.metrics.miss_rate * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Accuracy</span>
                  <span className="font-mono">{(result.metrics.accuracy * 100).toFixed(1)}%</span>
                </div>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Advisory Levels</h3>
              <div className="space-y-2 max-h-80 overflow-y-auto">
                {result.advisories.slice(0, 15).map((a) => (
                  <div
                    key={a.plot_id}
                    className={`p-2 rounded-lg border text-xs ${levelColors[a.level] || levelColors["Monitor"]}`}
                  >
                    <div className="flex justify-between items-center">
                      <span className="font-medium">Plot #{a.plot_id}</span>
                      <span className="font-mono">Score: {(a.score * 100).toFixed(0)}%</span>
                    </div>
                    <p className="mt-1">{a.level}</p>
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
