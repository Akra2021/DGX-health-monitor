import type { InfiniBandInfo } from '../types/dgx';

interface InfiniBandCardProps {
  ib: InfiniBandInfo;
}

function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

export function InfiniBandCard({ ib }: InfiniBandCardProps) {
  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-pink-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">InfiniBand</h3>
            <p className="text-gray-400 text-sm">{ib.interface_name}</p>
          </div>
        </div>
        <div className={`px-2 py-1 rounded text-xs font-medium ${ib.state === 'ACTIVE' ? 'bg-green-500/20 text-green-400' : 'bg-gray-500/20 text-gray-400'}`}>
          {ib.state}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div>
          <p className="text-gray-400 text-xs mb-1">Rate</p>
          <p className="text-sm font-semibold text-white">{ib.rate_gbps} Gbps</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Received</p>
          <p className="text-sm font-semibold text-green-400">{formatBytes(ib.rx_bytes)}</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Transmitted</p>
          <p className="text-sm font-semibold text-blue-400">{formatBytes(ib.tx_bytes)}</p>
        </div>
      </div>
    </div>
  );
}
