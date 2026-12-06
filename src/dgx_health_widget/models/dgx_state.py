from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class GpuHealth(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class PowerState(str, Enum):
    ON = "on"
    OFF = "off"
    RESTARTING = "restarting"
    STANDBY = "standby"
    UNKNOWN = "unknown"


class SystemStatus(str, Enum):
    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    MAINTENANCE = "maintenance"
    UNKNOWN = "unknown"


class GpuInfo(BaseModel):
    index: int
    name: str
    health: GpuHealth
    memory_used_mb: int = Field(ge=0)
    memory_total_mb: int = Field(ge=0)
    utilization_percent: int = Field(ge=0, le=100)
    temperature_c: int
    power_draw_w: float = Field(ge=0)
    power_limit_w: float = Field(ge=0)
    compute_processes: list[str] = Field(default_factory=list)


class CpuInfo(BaseModel):
    name: str
    cores: int
    utilization_percent: int = Field(ge=0, le=100)
    temperature_c: int
    power_draw_w: float = Field(ge=0)


class MemoryInfo(BaseModel):
    total_mb: int
    used_mb: int
    available_mb: int
    utilization_percent: int = Field(ge=0, le=100)


class StorageInfo(BaseModel):
    name: str
    total_gb: int
    used_gb: int
    available_gb: int
    utilization_percent: int = Field(ge=0, le=100)
    mount_point: str


class NetworkInfo(BaseModel):
    interface_name: str
    ip_address: str
    mac_address: str
    speed_mbps: int
    rx_bytes: int
    tx_bytes: int


class InfiniBandInfo(BaseModel):
    interface_name: str
    state: str
    rate_gbps: int
    rx_bytes: int
    tx_bytes: int


class DgxState(BaseModel):
    hostname: str
    ip_address: str
    model: str
    serial_number: str
    system_status: SystemStatus
    power_state: PowerState
    timestamp: datetime
    uptime_seconds: int

    cpu: CpuInfo
    memory: MemoryInfo
    gpus: list[GpuInfo]
    storage: list[StorageInfo]
    network: list[NetworkInfo]
    infini_band: list[InfiniBandInfo] | None = None

    firmware_version: str
    os_version: str
    cuda_version: str | None = None
    nvidia_driver_version: str | None = None

    error_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class DgxStateSummary(BaseModel):
    total: int
    online: int
    offline: int
    states: dict[str, SystemStatus]


class DgxStateResponse(BaseModel):
    dgx1: DgxState | None = None
    dgx2: DgxState | None = None
    summary: DgxStateSummary
    timestamp: datetime
    errors: list[str] = Field(default_factory=list)
