from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import DgxSettings, get_settings
from ..models.dgx_state import (
    CpuInfo,
    DgxState,
    GpuHealth,
    GpuInfo,
    InfiniBandInfo,
    MemoryInfo,
    NetworkInfo,
    PowerState,
    StorageInfo,
    SystemStatus,
)

logger = logging.getLogger(__name__)


class DgxClient:
    def __init__(self, settings: DgxSettings | None = None) -> None:
        self._settings = settings or get_settings()
        self._client: httpx.AsyncClient | None = None

    def _base_url(self, host: str, port: int) -> str:
        return f"https://{host}:{port}"

    async def _request(self, host: str, port: int, path: str) -> dict:
        base = self._base_url(host, port)
        async with httpx.AsyncClient(base_url=base, timeout=self._settings.request_timeout_seconds) as client:
            resp = await client.get(path)
            resp.raise_for_status()
            return resp.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def get_system_info(self, host: str, port: int) -> dict:
        return await self._request(host, port, "/api/system")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def get_gpu_info(self, host: str, port: int) -> dict:
        return await self._request(host, port, "/api/gpu")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
    async def get_node_state(self, host: str, port: int) -> dict:
        return await self._request(host, port, "/api/node/state")

    async def fetch_state(self, name: str, host: str, port: int) -> DgxState:
        if self._settings.use_mock_data:
            return self._mock_state(name, host)

        try:
            system = await self.get_system_info(host, port)
            gpu_data = await self.get_gpu_info(host, port)
            node = await self.get_node_state(host, port)

            return self._parse_state(name, host, system, gpu_data, node)
        except Exception as e:
            logger.error(f"Failed to fetch state from {name} ({host}): {e}")
            raise

    def _parse_state(
        self,
        name: str,
        host: str,
        system: dict,
        gpu_data: dict,
        node: dict,
    ) -> DgxState:
        return DgxState(
            hostname=system.get("hostname", name),
            ip_address=host,
            model=system.get("model", "DGX"),
            serial_number=system.get("serial_number", "UNKNOWN"),
            system_status=SystemStatus(system.get("status", "operational")),
            power_state=PowerState(node.get("power_state", "on")),
            timestamp=datetime.now(UTC),
            uptime_seconds=node.get("uptime_seconds", 0),
            cpu=CpuInfo(
                name=system.get("cpu_name", "Unknown CPU"),
                cores=system.get("cpu_cores", 0),
                utilization_percent=system.get("cpu_utilization", 0),
                temperature_c=system.get("cpu_temperature", 0),
                power_draw_w=system.get("cpu_power_w", 0.0),
            ),
            memory=MemoryInfo(
                total_mb=system.get("memory_total_mb", 0),
                used_mb=system.get("memory_used_mb", 0),
                available_mb=system.get("memory_available_mb", 0),
                utilization_percent=system.get("memory_utilization", 0),
            ),
            gpus=[
                GpuInfo(
                    index=i,
                    name=gpu.get("name", f"GPU-{i}"),
                    health=GpuHealth(gpu.get("health", "unknown")),
                    memory_used_mb=gpu.get("memory_used_mb", 0),
                    memory_total_mb=gpu.get("memory_total_mb", 0),
                    utilization_percent=gpu.get("utilization_percent", 0),
                    temperature_c=gpu.get("temperature_c", 0),
                    power_draw_w=gpu.get("power_draw_w", 0.0),
                    power_limit_w=gpu.get("power_limit_w", 0.0),
                    compute_processes=gpu.get("compute_processes", []),
                )
                for i, gpu in enumerate(gpu_data.get("gpus", []))
            ],
            storage=[
                StorageInfo(
                    name=disk.get("name", f"disk-{i}"),
                    total_gb=disk.get("total_gb", 0),
                    used_gb=disk.get("used_gb", 0),
                    available_gb=disk.get("available_gb", 0),
                    utilization_percent=disk.get("utilization_percent", 0),
                    mount_point=disk.get("mount_point", ""),
                )
                for i, disk in enumerate(system.get("storage", []))
            ],
            network=[
                NetworkInfo(
                    interface_name=net.get("interface_name", f"eth{i}"),
                    ip_address=net.get("ip_address", ""),
                    mac_address=net.get("mac_address", ""),
                    speed_mbps=net.get("speed_mbps", 0),
                    rx_bytes=net.get("rx_bytes", 0),
                    tx_bytes=net.get("tx_bytes", 0),
                )
                for i, net in enumerate(system.get("network", []))
            ],
            infini_band=[
                InfiniBandInfo(
                    interface_name=ib.get("interface_name", f"ib{i}"),
                    state=ib.get("state", "DOWN"),
                    rate_gbps=ib.get("rate_gbps", 0),
                    rx_bytes=ib.get("rx_bytes", 0),
                    tx_bytes=ib.get("tx_bytes", 0),
                )
                for i, ib in enumerate(system.get("infini_band", []))
            ] if system.get("infini_band") else None,
            firmware_version=system.get("firmware_version", "unknown"),
            os_version=system.get("os_version", "unknown"),
            cuda_version=system.get("cuda_version"),
            nvidia_driver_version=system.get("nvidia_driver_version"),
            error_messages=system.get("error_messages", []),
            warning_messages=system.get("warning_messages", []),
        )

    def _mock_state(self, name: str, host: str) -> DgxState:
        now = datetime.now(UTC)
        return DgxState(
            hostname=name,
            ip_address=host,
            model="DGX A100",
            serial_number=f"SN-{name.upper()}-001",
            system_status=SystemStatus.OPERATIONAL,
            power_state=PowerState.ON,
            timestamp=now,
            uptime_seconds=86400 * 7,
            cpu=CpuInfo(
                name="AMD EPYC 7742 64-Core",
                cores=128,
                utilization_percent=42,
                temperature_c=55,
                power_draw_w=185.5,
            ),
            memory=MemoryInfo(
                total_mb=1048576,
                used_mb=524288,
                available_mb=524288,
                utilization_percent=50,
            ),
            gpus=[
                GpuInfo(
                    index=i,
                    name="NVIDIA A100-SXM4-80GB",
                    health=GpuHealth.HEALTHY,
                    memory_used_mb=40960,
                    memory_total_mb=81920,
                    utilization_percent=67,
                    temperature_c=42 + i * 3,
                    power_draw_w=280.0 + i * 5.0,
                    power_limit_w=400.0,
                    compute_processes=[],
                )
                for i in range(8)
            ],
            storage=[
                StorageInfo(
                    name=f"NVMe SSD {i}",
                    total_gb=1920,
                    used_gb=960,
                    available_gb=960,
                    utilization_percent=50,
                    mount_point=f"/mnt/nvme{i}",
                )
                for i in range(4)
            ],
            network=[
                NetworkInfo(
                    interface_name="eth0",
                    ip_address="192.168.1.10",
                    mac_address="00:11:22:33:44:55",
                    speed_mbps=100000,
                    rx_bytes=1024000,
                    tx_bytes=2048000,
                ),
            ],
            infini_band=[
                InfiniBandInfo(
                    interface_name="ib0",
                    state="ACTIVE",
                    rate_gbps=200,
                    rx_bytes=512000,
                    tx_bytes=1024000,
                ),
            ],
            firmware_version="1.29.0",
            os_version="DGX OS 5.2 (Ubuntu 22.04)",
            cuda_version="12.2",
            nvidia_driver_version="535.154.05",
            error_messages=[],
            warning_messages=[],
        )
