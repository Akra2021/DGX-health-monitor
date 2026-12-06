import type { GpuHealth, SystemStatus, PowerState } from '../types/dgx';

interface StatusBadgeProps {
  status: GpuHealth | SystemStatus | PowerState | string;
  size?: 'sm' | 'md' | 'lg';
}

const statusConfig: Record<string, { color: string; bg: string; label: string }> = {
  healthy: { color: 'text-green-400', bg: 'bg-green-400', label: 'Healthy' },
  operational: { color: 'text-green-400', bg: 'bg-green-400', label: 'Operational' },
  degraded: { color: 'text-yellow-400', bg: 'bg-yellow-400', label: 'Degraded' },
  warning: { color: 'text-yellow-400', bg: 'bg-yellow-400', label: 'Warning' },
  critical: { color: 'text-red-400', bg: 'bg-red-400', label: 'Critical' },
  maintenance: { color: 'text-blue-400', bg: 'bg-blue-400', label: 'Maintenance' },
  on: { color: 'text-green-400', bg: 'bg-green-400', label: 'On' },
  off: { color: 'text-gray-400', bg: 'bg-gray-400', label: 'Off' },
  restarting: { color: 'text-yellow-400', bg: 'bg-yellow-400', label: 'Restarting' },
  standby: { color: 'text-blue-400', bg: 'bg-blue-400', label: 'Standby' },
  unknown: { color: 'text-gray-400', bg: 'bg-gray-400', label: 'Unknown' },
};

export function StatusBadge({ status, size = 'md' }: StatusBadgeProps) {
  const config = statusConfig[status.toLowerCase()] || {
    color: 'text-gray-400',
    bg: 'bg-gray-400',
    label: status,
  };

  const sizeClasses = {
    sm: 'px-1.5 py-0.5 text-xs',
    md: 'px-2 py-1 text-sm',
    lg: 'px-3 py-1.5 text-base',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full font-medium ${config.color} ${sizeClasses[size]}`}
    >
      <span className={`w-2 h-2 rounded-full ${config.bg}`} />
      {config.label}
    </span>
  );
}
