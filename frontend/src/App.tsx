import { useState, useEffect } from "react";
import { Routes, Route, useLocation } from "react-router-dom";
import { AnimatePresence } from "framer-motion";
import Sidebar from "./components/Sidebar";
import SimulationBanner from "./components/SimulationBanner";
import Dashboard from "./pages/Dashboard";
import SimulatorPage from "./pages/Simulator";
import CropClassification from "./pages/CropClassification";
import GrowthStage from "./pages/GrowthStage";
import WaterAdvisory from "./pages/WaterAdvisory";
import Metrics from "./pages/Metrics";
import Settings from "./pages/Settings";
import About from "./pages/About";

export default function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const location = useLocation();

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, [darkMode]);

  return (
    <div className="flex h-screen overflow-hidden bg-gray-50 dark:bg-gray-950">
      <Sidebar
        open={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
        darkMode={darkMode}
        onToggleDark={() => setDarkMode(!darkMode)}
      />
      <div className="flex-1 flex flex-col overflow-hidden">
        <SimulationBanner />
        <main className="flex-1 overflow-y-auto p-4 md:p-6">
          <AnimatePresence mode="wait">
            <Routes location={location} key={location.pathname}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/simulator" element={<SimulatorPage />} />
              <Route path="/classify" element={<CropClassification />} />
              <Route path="/stage" element={<GrowthStage />} />
              <Route path="/advisory" element={<WaterAdvisory />} />
              <Route path="/metrics" element={<Metrics />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="/about" element={<About />} />
            </Routes>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}
