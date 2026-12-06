import { useState, useEffect, useCallback } from 'react';
import type { DgxStateResponse } from '../types/dgx';

const API_BASE = '/api/v1/dgx';

export function useDgxHealth() {
  const [data, setData] = useState<DgxStateResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  const fetchData = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/state`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const result: DgxStateResponse = await response.json();
      setData(result);
      setError(null);
      setLastUpdate(new Date());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [fetchData]);

  return { data, loading, error, lastUpdate, refetch: fetchData };
}

export function useDgxHistory() {
  const [history, setHistory] = useState<{
    timestamp: string;
    gpuUtilization: number[];
    gpuMemory: number[];
    gpuTemp: number[];
    cpuUtilization: number;
    memoryUtilization: number;
  }[]>([]);
  const [loading] = useState(false);

  const addDataPoint = useCallback((dgxState: DgxStateResponse) => {
    const now = new Date().toISOString();
    const point = {
      timestamp: now,
      gpuUtilization: dgxState.dgx1?.gpus.map(g => g.utilization_percent) || [],
      gpuMemory: dgxState.dgx1?.gpus.map(g => (g.memory_used_mb / g.memory_total_mb) * 100) || [],
      gpuTemp: dgxState.dgx1?.gpus.map(g => g.temperature_c) || [],
      cpuUtilization: dgxState.dgx1?.cpu.utilization_percent || 0,
      memoryUtilization: dgxState.dgx1?.memory.utilization_percent || 0,
    };
    setHistory(prev => [...prev.slice(-59), point]);
  }, []);

  return { history, addDataPoint, loading };
}