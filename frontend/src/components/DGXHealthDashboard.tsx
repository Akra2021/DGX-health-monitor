import { useEffect } from 'react';
import { useDgxHealth } from '../hooks/useDgx';
import { GpuCard } from './GpuCard';
import { CpuCard } from './CpuCard';
import { MemoryCard } from './MemoryCard';
import { StorageCard } from './StorageCard';
import { NetworkCard } from './NetworkCard';
import { InfiniBandCard } from './InfiniBandCard';
import { StatusBadge } from './StatusBadge';

export function DGXHealthDashboard() {
  const { data, loading, error, lastUpdate, refetch } = useDgxHealth();

  useEffect(() => {
    document.title = 'DGX Health - Monitoring';
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-gray-400">Loading DGX Health data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-center max-w-md">
          <div className="w-16 h-16 bg-red-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <h2 className="text-xl font-semibold text-white mb-2">Connection Error</h2>
          <p className="text-gray-400 mb-4">{error}</p>
          <button
            onClick={refetch}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  const dgx = data?.dgx1;

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <header className="bg-gray-800 border-b border-gray-700 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
                </svg>
              </div>
              <div>
                <h1 className="text-xl font-semibold">DGX Health Monitor</h1>
                <p className="text-sm text-gray-400">
                  {dgx?.hostname || 'N/A'} - {dgx?.model || 'N/A'}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              {dgx && <StatusBadge status={dgx.system_status} size="lg" />}
              <div className="text-sm text-gray-400">
                Last update: {lastUpdate ? lastUpdate.toLocaleTimeString() : 'N/A'}
              </div>
              <button
                onClick={refetch}
                className="p-2 hover:bg-gray-700 rounded-lg transition-colors"
                title="Refresh"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        {dgx && (
          <>
            <section>
              <h2 className="text-lg font-medium text-gray-300 mb-4">System Information</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">Serial Number</p>
                  <p className="text-white font-mono text-sm">{dgx.serial_number}</p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">IP Address</p>
                  <p className="text-white font-mono text-sm">{dgx.ip_address}</p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">Power State</p>
                  <p className="text-white font-medium"><StatusBadge status={dgx.power_state} /></p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">Uptime</p>
                  <p className="text-white font-medium">
                    {dgx.uptime_seconds > 0
                      ? `${Math.floor(dgx.uptime_seconds / 86400)}d ${Math.floor((dgx.uptime_seconds % 86400) / 3600)}h`
                      : 'N/A'}
                  </p>
                </div>
              </div>
            </section>

            <section>
              <h2 className="text-lg font-medium text-gray-300 mb-4">GPU Information</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {dgx.gpus.map((gpu) => (
                  <GpuCard key={gpu.index} gpu={gpu} />
                ))}
              </div>
            </section>

            <section className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <CpuCard cpu={dgx.cpu} />
              <MemoryCard memory={dgx.memory} />
            </section>

            <section>
              <h2 className="text-lg font-medium text-gray-300 mb-4">Storage</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {dgx.storage.map((storage, index) => (
                  <StorageCard key={index} storage={storage} />
                ))}
              </div>
            </section>

            <section>
              <h2 className="text-lg font-medium text-gray-300 mb-4">Network</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {dgx.network.map((net, index) => (
                  <NetworkCard key={index} network={net} />
                ))}
                {dgx.infini_band && dgx.infini_band.map((ib, index) => (
                  <InfiniBandCard key={index} ib={ib} />
                ))}
              </div>
            </section>

            <section>
              <h2 className="text-lg font-medium text-gray-300 mb-4">Software & Firmware</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">OS Version</p>
                  <p className="text-white font-medium text-sm">{dgx.os_version}</p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">CUDA Version</p>
                  <p className="text-white font-medium text-sm">{dgx.cuda_version || 'N/A'}</p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">NVIDIA Driver</p>
                  <p className="text-white font-medium text-sm">{dgx.nvidia_driver_version || 'N/A'}</p>
                </div>
                <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
                  <p className="text-gray-400 text-xs mb-1">Firmware</p>
                  <p className="text-white font-medium text-sm">{dgx.firmware_version}</p>
                </div>
              </div>
            </section>

            {dgx.error_messages.length > 0 && (
              <section>
                <h2 className="text-lg font-medium text-red-400 mb-4">Errors</h2>
                <div className="space-y-2">
                  {dgx.error_messages.map((error, index) => (
                    <div key={index} className="bg-red-500/10 border border-red-500/30 rounded-lg p-4">
                      <p className="text-red-400 text-sm">{error}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}

            {dgx.warning_messages.length > 0 && (
              <section>
                <h2 className="text-lg font-medium text-yellow-400 mb-4">Warnings</h2>
                <div className="space-y-2">
                  {dgx.warning_messages.map((warning, index) => (
                    <div key={index} className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-4">
                      <p className="text-yellow-400 text-sm">{warning}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </>
        )}

        {!dgx && (
          <div className="text-center py-12">
            <p className="text-gray-400">No DGX data available</p>
          </div>
        )}
      </main>
    </div>
  );
}
