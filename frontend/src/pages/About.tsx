import { motion } from "framer-motion";

export default function About() {
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">About AgriSense AI</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Simulated Satellite-Index Crop Classification & Growth-Stage Aware Water-Deficit Advisory Platform
        </p>
      </div>

      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-6 space-y-4">
        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Project Overview</h2>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-2 leading-relaxed">
            AgriSense AI is a demonstration platform for smart agriculture that uses synthetically generated
            satellite vegetation indices (NDVI, NDMI) to perform crop classification, growth stage estimation,
            and water-deficit advisory generation. The entire pipeline — from data generation to machine learning
            inference — is simulated using realistic mathematical models.
          </p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Technology Stack</h2>
          <div className="mt-2 grid grid-cols-2 gap-3 text-sm">
            <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p className="font-medium text-gray-700 dark:text-gray-300">Frontend</p>
              <p className="text-gray-500 mt-1">React 19, Vite, TypeScript, Tailwind CSS, Recharts, Framer Motion</p>
            </div>
            <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p className="font-medium text-gray-700 dark:text-gray-300">Backend</p>
              <p className="text-gray-500 mt-1">Python 3.12, FastAPI, NumPy, Pandas, Scikit-learn, XGBoost</p>
            </div>
            <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p className="font-medium text-gray-700 dark:text-gray-300">Simulation</p>
              <p className="text-gray-500 mt-1">Logistic growth, weather models, water stress, cloud gap, noise</p>
            </div>
            <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
              <p className="font-medium text-gray-700 dark:text-gray-300">Deployment</p>
              <p className="text-gray-500 mt-1">Docker, Docker Compose, Uvicorn</p>
            </div>
          </div>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Architecture</h2>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-2 leading-relaxed">
            The platform consists of a Python/FastAPI backend that generates synthetic agricultural data,
            trains machine learning models, and serves REST API endpoints. The React frontend provides an
            interactive dashboard for visualization, simulation control, and model evaluation.
          </p>
          <div className="mt-3 p-3 bg-gray-50 dark:bg-gray-800 rounded-lg text-xs font-mono text-gray-600 dark:text-gray-400">
            <p>smart-irrigation/</p>
            <p className="pl-4">frontend/ — React + Vite + TypeScript</p>
            <p className="pl-4">backend/</p>
            <p className="pl-8">simulator/ — Crop, weather, soil, stress, noise, cloud, satellite models</p>
            <p className="pl-8">ml/ — Feature engineering, classifiers, stage estimator, metrics</p>
            <p className="pl-8">advisory/ — Irrigation advisory engine</p>
            <p className="pl-8">api/ — FastAPI routes and schemas</p>
            <p className="pl-4">docker-compose.yml — One-command deployment</p>
          </div>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Honesty Statement</h2>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-2 leading-relaxed">
            All vegetation, moisture, crop-growth, weather, and water-stress data shown in this application
            are synthetically generated for demonstration purposes only. They are not derived from real
            satellite imagery or validated agronomic observations. This project is intended to showcase
            the architecture and workflow of an AI-powered agricultural advisory system.
          </p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Limitations</h2>
          <ul className="mt-2 text-sm text-gray-600 dark:text-gray-400 space-y-1 list-disc pl-5">
            <li>Synthetic data does not capture all real-world variability</li>
            <li>Models are trained on simulated data, not real field observations</li>
            <li>Weather patterns are simplified representations</li>
            <li>Soil-moisture dynamics are approximated</li>
            <li>Growth stages assume idealized conditions</li>
          </ul>
        </section>
      </div>
    </motion.div>
  );
}
