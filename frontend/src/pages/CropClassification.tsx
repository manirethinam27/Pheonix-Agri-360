import { useState } from "react";
import { motion } from "framer-motion";
import { useClassify } from "../hooks/useSimulator";
import { ConfusionMatrix, SimpleBarChart } from "../components/Charts";
import type { ClassifyResponse } from "../types";

export default function CropClassification() {
  const [result, setResult] = useState<ClassifyResponse | null>(null);
  const classifyMut = useClassify();

  const handleClassify = async () => {
    const res = await classifyMut.mutateAsync();
    setResult(res);
  };

  const importanceData = result?.feature_importance?.slice(0, 10).map((f) => ({
    label: f.feature,
    value: f.importance,
  })) || [];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Crop Classification</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Classify crops from observed NDVI/NDMI time series using Random Forest
        </p>
      </div>

      <div className="flex gap-3">
        <button
          onClick={handleClassify}
          disabled={classifyMut.isPending}
          className="px-6 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium text-sm transition-colors disabled:opacity-50"
        >
          {classifyMut.isPending ? "Classifying..." : "Run Crop Classification"}
        </button>
      </div>

      {classifyMut.isPending && (
        <div className="flex items-center justify-center h-32">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
        </div>
      )}

      {result && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Confusion Matrix</h3>
              <ConfusionMatrix matrix={result.metrics.confusion_matrix} labels={result.metrics.labels} />
              <div className="mt-4 grid grid-cols-3 gap-2 text-center text-sm">
                <div>
                  <p className="text-gray-500">Accuracy</p>
                  <p className="text-xl font-bold text-primary-600">{(result.metrics.accuracy * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Precision</p>
                  <p className="text-xl font-bold text-blue-600">{(result.metrics.precision * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">F1 Score</p>
                  <p className="text-xl font-bold text-purple-600">{(result.metrics.f1 * 100).toFixed(1)}%</p>
                </div>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <SimpleBarChart data={importanceData} title="Top Feature Importance" height={300} />
            </div>
          </div>

          <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
            <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">Predictions</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-gray-200 dark:border-gray-700">
                    <th className="text-left p-2 font-medium text-gray-500">Plot ID</th>
                    <th className="text-left p-2 font-medium text-gray-500">Actual</th>
                    <th className="text-left p-2 font-medium text-gray-500">Predicted</th>
                    <th className="text-right p-2 font-medium text-gray-500">Confidence</th>
                    <th className="text-right p-2 font-medium text-gray-500">Correct</th>
                  </tr>
                </thead>
                <tbody>
                  {result.predictions.slice(0, 20).map((p) => (
                    <tr key={p.plot_id} className="border-b border-gray-100 dark:border-gray-800">
                      <td className="p-2 font-mono">{p.plot_id}</td>
                      <td className="p-2">{p.actual}</td>
                      <td className="p-2">{p.predicted}</td>
                      <td className="p-2 text-right font-mono">{(p.confidence * 100).toFixed(1)}%</td>
                      <td className="p-2 text-right">
                        {p.predicted === p.actual ? (
                          <span className="text-primary-600 font-bold">Yes</span>
                        ) : (
                          <span className="text-red-600 font-bold">No</span>
                        )}
                      </td>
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
