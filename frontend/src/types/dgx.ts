export type GpuHealth = 'healthy' | 'degraded' | 'critical' | 'unknown';
export type PowerState = 'on' | 'off' | 'restarting' | 'standby' | 'unknown';
export type SystemStatus = 'operational' | 'degraded' | 'critical' | 'maintenance' | 'unknown';

export interface GpuInfo {
  index: number;
  name: string;
  health: GpuHealth;
  memory_used_mb: number;
  memory_total_mb: number;
  utilization_percent: number;
  temperature_c: number;
  power_draw_w: number;
  power_limit_w: number;
  compute_processes: string[];
}

export interface CpuInfo {
  name: string;
  cores: number;
  utilization_percent: number;
  temperature_c: number;
  power_draw_w: number;
}

export interface MemoryInfo {
  total_mb: number;
  used_mb: number;
  available_mb: number;
  utilization_percent: number;
}

export interface StorageInfo {
  name: string;
  total_gb: number;
  used_gb: number;
  available_gb: number;
  utilization_percent: number;
  mount_point: string;
}

export interface NetworkInfo {
  interface_name: string;
  ip_address: string;
  mac_address: string;
  speed_mbps: number;
  rx_bytes: number;
  tx_bytes: number;
}

export interface InfiniBandInfo {
  interface_name: string;
  state: string;
  rate_gbps: number;
  rx_bytes: number;
  tx_bytes: number;
}

export interface DgxState {
  hostname: string;
  ip_address: string;
  model: string;
  serial_number: string;
  system_status: SystemStatus;
  power_state: PowerState;
  timestamp: string;
  uptime_seconds: number;
  cpu: CpuInfo;
  memory: MemoryInfo;
  gpus: GpuInfo[];
  storage: StorageInfo[];
  network: NetworkInfo[];
  infini_band: InfiniBandInfo[] | null;
  firmware_version: string;
  os_version: string;
  cuda_version: string | null;
  nvidia_driver_version: string | null;
  error_messages: string[];
  warning_messages: string[];
}

export interface DgxStateSummary {
  total: number;
  online: number;
  offline: number;
  states: Record<string, SystemStatus>;
}

export interface DgxStateResponse {
  dgx1: DgxState | null;
  dgx2: DgxState | null;
  summary: DgxStateSummary;
  timestamp: string;
  errors: string[];
}
