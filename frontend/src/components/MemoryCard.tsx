import { LineChart, ResponsiveContainer, YAxis, Line } from 'recharts';
import type { MemoryInfo } from '../types/dgx';

interface MemoryCardProps {
  memory: MemoryInfo;
  history?: number[];
}

export function MemoryCard({ memory, history = [] }: MemoryCardProps) {
  const usagePercent = memory.utilization_percent;
  const status =
    usagePercent > 90 ? 'critical' : usagePercent > 75 ? 'warning' : 'normal';

  const chartData = history.map((v, i) => ({ value: v, index: i }));

  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">Memory</h3>
            <p className="text-gray-400 text-sm">System RAM</p>
          </div>
        </div>
      </div>

      {chartData.length > 0 && (
        <div className="h-16 mb-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <YAxis domain={[0, 100]} hide />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#a855f7"
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="mb-4">
        <div className="flex justify-between text-sm mb-2">
          <span className="text-gray-400">Usage</span>
          <span className="text-white font-medium">{usagePercent}%</span>
        </div>
        <div className="h-3 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all ${
              status === 'critical' ? 'bg-red-500' : status === 'warning' ? 'bg-yellow-500' : 'bg-purple-500'
            }`}
            style={{ width: `${usagePercent}%` }}
          />
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 text-center">
        <div>
          <p className="text-gray-400 text-xs mb-1">Used</p>
          <p className="text-sm font-semibold text-white">{(memory.used_mb / 1024).toFixed(0)} GB</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Available</p>
          <p className="text-sm font-semibold text-green-400">{(memory.available_mb / 1024).toFixed(0)} GB</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Total</p>
          <p className="text-sm font-semibold text-white">{(memory.total_mb / 1024).toFixed(0)} GB</p>
        </div>
      </div>
    </div>
  );
}
