import type { StorageInfo } from '../types/dgx';

interface StorageCardProps {
  storage: StorageInfo;
}

export function StorageCard({ storage }: StorageCardProps) {
  const usagePercent = storage.utilization_percent;
  const status =
    usagePercent > 90 ? 'critical' : usagePercent > 75 ? 'warning' : 'normal';

  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-orange-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">{storage.name}</h3>
            <p className="text-gray-400 text-sm">{storage.mount_point}</p>
          </div>
        </div>
      </div>

      <div className="mb-4">
        <div className="flex justify-between text-sm mb-2">
          <span className="text-gray-400">Usage</span>
          <span className="text-white font-medium">{usagePercent.toFixed(1)}%</span>
        </div>
        <div className="h-3 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full rounded-full transition-all ${
              status === 'critical' ? 'bg-red-500' : status === 'warning' ? 'bg-yellow-500' : 'bg-orange-500'
            }`}
            style={{ width: `${usagePercent}%` }}
          />
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 text-center">
        <div>
          <p className="text-gray-400 text-xs mb-1">Used</p>
          <p className="text-sm font-semibold text-white">{storage.used_gb.toFixed(0)} GB</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Available</p>
          <p className="text-sm font-semibold text-green-400">{storage.available_gb.toFixed(0)} GB</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Total</p>
          <p className="text-sm font-semibold text-white">{storage.total_gb.toFixed(0)} GB</p>
        </div>
      </div>
    </div>
  );
}
