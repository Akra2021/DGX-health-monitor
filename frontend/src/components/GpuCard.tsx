import { LineChart, ResponsiveContainer, YAxis, Tooltip, Line } from 'recharts';
import type { GpuInfo } from '../types/dgx';
import { StatusBadge } from './StatusBadge';

interface GpuCardProps {
  gpu: GpuInfo;
  history?: { temp: number; util: number }[];
}

export function GpuCard({ gpu, history = [] }: GpuCardProps) {
  const tempStatus =
    gpu.temperature_c > 80 ? 'critical' : gpu.temperature_c > 70 ? 'warning' : 'normal';

  const memoryPercent = (gpu.memory_used_mb / gpu.memory_total_mb) * 100;
  const memoryStatus =
    memoryPercent > 90 ? 'critical' : memoryPercent > 75 ? 'warning' : 'normal';

  const chartData = history.length > 0
    ? history.map((h, i) => ({ temp: h.temp, util: h.util, index: i }))
    : [];

  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">{gpu.name}</h3>
            <p className="text-gray-400 text-sm">GPU {gpu.index}</p>
          </div>
        </div>
        <StatusBadge status={gpu.health} />
      </div>

      {chartData.length > 0 && (
        <div className="h-20 mb-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <YAxis domain={[0, 100]} hide />
              <Tooltip
                contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
                labelStyle={{ color: '#9ca3af' }}
              />
              <Line
                type="monotone"
                dataKey="temp"
                stroke="#ef4444"
                strokeWidth={2}
                dot={false} isAnimationActive={false}
                name="Temp °C"
              />
              <Line
                type="monotone"
                dataKey="util"
                stroke="#3b82f6"
                strokeWidth={2}
                dot={false} isAnimationActive={false}
                name="Util %"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-gray-400 text-xs mb-1">Temperature</p>
          <p className={`text-lg font-semibold ${tempStatus === 'critical' ? 'text-red-400' : tempStatus === 'warning' ? 'text-yellow-400' : 'text-white'}`}>
            {gpu.temperature_c}°C
          </p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Utilization</p>
          <p className="text-lg font-semibold text-white">
            {gpu.utilization_percent}%
          </p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Memory</p>
          <p className={`text-lg font-semibold ${memoryStatus === 'critical' ? 'text-red-400' : memoryStatus === 'warning' ? 'text-yellow-400' : 'text-white'}`}>
            {Math.round(gpu.memory_used_mb / 1024)} / {Math.round(gpu.memory_total_mb / 1024)} GB
          </p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Power</p>
          <p className="text-lg font-semibold text-white">
            {gpu.power_draw_w.toFixed(0)} / {gpu.power_limit_w} W
          </p>
        </div>
      </div>

      <div className="mt-4">
        <div className="flex justify-between text-xs text-gray-400 mb-1">
          <span>Memory Usage</span>
          <span>{memoryPercent.toFixed(1)}%</span>
        </div>
        <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all ${
              memoryStatus === 'critical' ? 'bg-red-500' : memoryStatus === 'warning' ? 'bg-yellow-500' : 'bg-blue-500'
            }`}
            style={{ width: `${memoryPercent}%` }}
          />
        </div>
      </div>
    </div>
  );
}
