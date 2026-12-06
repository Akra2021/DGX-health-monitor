import type { ReactNode } from 'react';
import { LineChart, Line, ResponsiveContainer, YAxis } from 'recharts';

interface MetricCardProps {
  title: string;
  icon: ReactNode;
  value: string | number;
  unit?: string;
  chartData?: number[];
  chartColor?: string;
  status?: 'normal' | 'warning' | 'critical';
}

export function MetricCard({
  title,
  icon,
  value,
  unit,
  chartData,
  chartColor: _chartColor = '#3b82f6',
  status = 'normal',
}: MetricCardProps) {
  const statusColors = {
    normal: 'border-gray-700',
    warning: 'border-yellow-500',
    critical: 'border-red-500',
  };

  const chartColorMap: Record<string, string> = {
    normal: '#3b82f6',
    warning: '#eab308',
    critical: '#ef4444',
  };

  return (
    <div
      className={`bg-gray-800 rounded-lg p-4 border ${statusColors[status]} flex flex-col gap-3`}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-gray-400">
          {icon}
          <span className="text-sm font-medium">{title}</span>
        </div>
      </div>

      <div className="flex items-end justify-between">
        <div>
          <span className="text-2xl font-bold text-white">{value}</span>
          {unit && <span className="text-gray-400 ml-1">{unit}</span>}
        </div>

        {chartData && chartData.length > 0 && (
          <div className="w-24 h-10">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData.map((v, i) => ({ value: v, index: i }))}>
                <YAxis domain={[0, 100]} hide />
                <Line
                  type="monotone"
                  dataKey="value"
                  stroke={chartColorMap[status]}
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}
