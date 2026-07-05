import { NavLink } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import {
  ChartBarIcon,
  Cog6ToothIcon,
  Square3Stack3DIcon,
  DocumentTextIcon,
  BeakerIcon,
  ShieldExclamationIcon,
  SunIcon,
  MoonIcon,
  Bars3Icon,
  XMarkIcon,
  TreePuzzleIcon,
  PlayIcon,
} from "../utils/icons";

interface SidebarProps {
  open: boolean;
  onToggle: () => void;
  darkMode: boolean;
  onToggleDark: () => void;
}

const navItems = [
  { path: "/", label: "Dashboard", icon: ChartBarIcon },
  { path: "/simulator", label: "Simulator", icon: PlayIcon },
  { path: "/classify", label: "Crop Classification", icon: TreePuzzleIcon },
  { path: "/stage", label: "Growth Stage", icon: DocumentTextIcon },
  { path: "/advisory", label: "Water Advisory", icon: ShieldExclamationIcon },
  { path: "/metrics", label: "Metrics", icon: Square3Stack3DIcon },
  { path: "/settings", label: "Settings", icon: Cog6ToothIcon },
  { path: "/about", label: "About", icon: BeakerIcon },
];

export default function Sidebar({ open, onToggle, darkMode, onToggleDark }: SidebarProps) {
  return (
    <>
      <button
        onClick={onToggle}
        className="fixed top-3 left-3 z-50 p-2 rounded-lg bg-white dark:bg-gray-800 shadow-md border border-gray-200 dark:border-gray-700 md:hidden"
      >
        {open ? <XMarkIcon className="h-5 w-5" /> : <Bars3Icon className="h-5 w-5" />}
      </button>

      <AnimatePresence mode="wait">
        {open && (
          <motion.aside
            initial={{ x: -280 }}
            animate={{ x: 0 }}
            exit={{ x: -280 }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
            className="fixed md:relative z-40 h-full w-64 bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 flex flex-col shrink-0"
          >
            <div className="p-4 border-b border-gray-200 dark:border-gray-800">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg bg-primary-500 flex items-center justify-center">
                  <span className="text-white font-bold text-sm">360</span>
                </div>
                <div>
                  <h1 className="font-bold text-sm">Agri</h1>
                  <p className="text-xs text-gray-500 dark:text-gray-400">Smart Agriculture</p>
                </div>
              </div>
            </div>

            <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
              {navItems.map((item) => (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === "/"}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                      isActive
                        ? "bg-primary-50 dark:bg-primary-900/20 text-primary-700 dark:text-primary-300 font-medium"
                        : "text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800"
                    }`
                  }
                >
                  <item.icon className="h-5 w-5 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </nav>

            <div className="p-3 border-t border-gray-200 dark:border-gray-800">
              <button
                onClick={onToggleDark}
                className="flex items-center gap-3 w-full px-3 py-2.5 rounded-lg text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
              >
                {darkMode ? <SunIcon className="h-5 w-5" /> : <MoonIcon className="h-5 w-5" />}
                <span>{darkMode ? "Light Mode" : "Dark Mode"}</span>
              </button>
            </div>
          </motion.aside>
        )}
      </AnimatePresence>
    </>
  );
}
