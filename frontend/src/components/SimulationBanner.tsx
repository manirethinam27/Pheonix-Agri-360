import { InformationCircleIcon } from "@heroicons/react/24/outline";

export default function SimulationBanner() {
  return (
    <div className="bg-amber-50 dark:bg-amber-950 border-b border-amber-200 dark:border-amber-800 px-4 py-2">
      <div className="flex items-center gap-2 text-xs text-amber-800 dark:text-amber-200">
        <InformationCircleIcon className="h-4 w-4 shrink-0" />
        <p>
          Simulation Notice: All vegetation, moisture, crop-growth, weather, and water-stress data shown
          in this application are synthetically generated for demonstration purposes only. They are not
          derived from real satellite imagery or validated agronomic observations.
        </p>
      </div>
    </div>
  );
}
