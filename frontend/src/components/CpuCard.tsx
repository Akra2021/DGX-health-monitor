import { LineChart, ResponsiveContainer, YAxis, Line } from 'recharts';
import type { CpuInfo } from '../types/dgx';

interface CpuCardProps {
  cpu: CpuInfo;
  history?: number[];
}

export function CpuCard({ cpu, history = [] }: CpuCardProps) {
  const tempStatus =
    cpu.temperature_c > 85 ? 'critical' : cpu.temperature_c > 75 ? 'warning' : 'normal';

  const chartData = history.map((v, i) => ({ value: v, index: i }));

  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">CPU</h3>
            <p className="text-gray-400 text-sm">{cpu.name}</p>
          </div>
        </div>
        <div className="text-white font-medium">{cpu.cores} cores</div>
      </div>

      {chartData.length > 0 && (
        <div className="h-16 mb-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <YAxis domain={[0, 100]} hide />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#22c55e"
                strokeWidth={2}
                dot={false} isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-gray-400 text-xs mb-1">Utilization</p>
          <p className="text-lg font-semibold text-white">{cpu.utilization_percent}%</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Temperature</p>
          <p className={`text-lg font-semibold ${tempStatus === 'critical' ? 'text-red-400' : tempStatus === 'warning' ? 'text-yellow-400' : 'text-white'}`}>
            {cpu.temperature_c}°C
          </p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Power Draw</p>
          <p className="text-lg font-semibold text-white">{cpu.power_draw_w.toFixed(1)} W</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Cores</p>
          <p className="text-lg font-semibold text-white">{cpu.cores}</p>
        </div>
      </div>
    </div>
  );
}
