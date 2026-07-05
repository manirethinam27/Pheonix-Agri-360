import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend, Area, AreaChart, PieChart, Pie, Cell,
} from "recharts";

const COLORS = ["#22c55e", "#3b82f6", "#f59e0b", "#ef4444", "#8b5cf6", "#06b6d4"];

interface TimeSeriesChartProps {
  data: { day: number; ndvi?: number; ndmi?: number; ndvi_clean?: number; ndmi_clean?: number }[];
  lines: { key: string; color: string; name: string; dashed?: boolean }[];
  title?: string;
  height?: number;
}

export function TimeSeriesChart({ data, lines, title, height = 300 }: TimeSeriesChartProps) {
  return (
    <div>
      {title && <h3 className="text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">{title}</h3>}
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.3} />
          <XAxis dataKey="day" tick={{ fontSize: 11 }} />
          <YAxis domain={[-0.3, 1]} tick={{ fontSize: 11 }} />
          <Tooltip
            contentStyle={{
              backgroundColor: "rgba(17,24,39,0.9)",
              border: "1px solid #374151",
              borderRadius: "8px",
              color: "#fff",
              fontSize: "12px",
            }}
          />
          <Legend />
          {lines.map((l) => (
            <Line
              key={l.key}
              type="monotone"
              dataKey={l.key}
              stroke={l.color}
              name={l.name}
              strokeDasharray={l.dashed ? "5 5" : undefined}
              dot={false}
              connectNulls={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

interface BarChartProps {
  data: { label: string; value: number; color?: string }[];
  title?: string;
  height?: number;
}

export function SimpleBarChart({ data, title, height = 250 }: BarChartProps) {
  return (
    <div>
      {title && <h3 className="text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">{title}</h3>}
      <ResponsiveContainer width="100%" height={height}>
        <BarChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.3} />
          <XAxis dataKey="label" tick={{ fontSize: 11 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip
            contentStyle={{
              backgroundColor: "rgba(17,24,39,0.9)",
              border: "1px solid #374151",
              borderRadius: "8px",
              color: "#fff",
              fontSize: "12px",
            }}
          />
          <Bar dataKey="value" radius={[4, 4, 0, 0]}>
            {data.map((_, idx) => (
              <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

interface PieChartProps {
  data: { name: string; value: number }[];
  title?: string;
  height?: number;
}

export function SimplePieChart({ data, title, height = 280 }: PieChartProps) {
  return (
    <div>
      {title && <h3 className="text-sm font-medium mb-2 text-gray-700 dark:text-gray-300">{title}</h3>}
      <ResponsiveContainer width="100%" height={height}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            outerRadius={80}
            dataKey="value"
            label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
          >
            {data.map((_, idx) => (
              <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              backgroundColor: "rgba(17,24,39,0.9)",
              border: "1px solid #374151",
              borderRadius: "8px",
              color: "#fff",
              fontSize: "12px",
            }}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

interface ConfusionMatrixProps {
  matrix: number[][];
  labels: string[];
}

export function ConfusionMatrix({ matrix, labels }: ConfusionMatrixProps) {
  const maxVal = Math.max(...matrix.flat(), 1);
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full text-xs">
        <thead>
          <tr>
            <th className="p-1"></th>
            {labels.map((l) => (
              <th key={l} className="p-1 text-center font-medium text-gray-600 dark:text-gray-400">{l}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, i) => (
            <tr key={i}>
              <td className="p-1 font-medium text-gray-600 dark:text-gray-400 text-right">{labels[i]}</td>
              {row.map((val, j) => (
                <td
                  key={j}
                  className="p-1 text-center font-mono"
                  style={{
                    backgroundColor: `rgba(34, 197, 94, ${val / maxVal})`,
                    color: val / maxVal > 0.5 ? "#fff" : undefined,
                  }}
                >
                  {val}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
