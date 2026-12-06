import type { NetworkInfo } from '../types/dgx';

interface NetworkCardProps {
  network: NetworkInfo;
}

function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

export function NetworkCard({ network }: NetworkCardProps) {
  return (
    <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center">
            <svg className="w-6 h-6 text-cyan-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8.111 16.404a5.5 5.5 0 017.778 0M12 20h.01m-7.08-7.071c3.904-3.905 10.236-3.905 14.141 0M1.394 9.393c5.857-5.857 15.355-5.857 21.213 0" />
            </svg>
          </div>
          <div>
            <h3 className="text-white font-medium">{network.interface_name}</h3>
            <p className="text-gray-400 text-sm">{network.ip_address}</p>
          </div>
        </div>
        <div className="text-xs text-gray-500">{network.mac_address}</div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-gray-400 text-xs mb-1">Speed</p>
          <p className="text-sm font-semibold text-white">{network.speed_mbps} Mbps</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">MAC Address</p>
          <p className="text-sm font-semibold text-gray-300">{network.mac_address}</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Received</p>
          <p className="text-sm font-semibold text-green-400">{formatBytes(network.rx_bytes)}</p>
        </div>
        <div>
          <p className="text-gray-400 text-xs mb-1">Transmitted</p>
          <p className="text-sm font-semibold text-blue-400">{formatBytes(network.tx_bytes)}</p>
        </div>
      </div>
    </div>
  );
}
