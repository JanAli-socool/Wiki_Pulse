import { useEffect, useRef, useCallback } from 'react';
import { createWSConnection, reconnectWS } from '@/api/client';
import { useDashboardStore } from '@/store/useDashboardStore';
import type { EditView, StatsSnapshot } from '@/types';

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const { addEdit, setStats, setConnected, setConnectionError } = useDashboardStore();

  const handleEdit = useCallback((edit: EditView) => {
    addEdit(edit);
  }, [addEdit]);

  const handleStats = useCallback((stats: StatsSnapshot) => {
    setStats(stats);
  }, [setStats]);

  const handleOpen = useCallback(() => {
    setConnected(true);
    setConnectionError(null);
  }, [setConnected, setConnectionError]);

  const handleClose = useCallback(() => {
    setConnected(false);
  }, [setConnected]);

  const handleError = useCallback((error: Event) => {
    setConnectionError('WebSocket connection error');
    console.error('WS Error:', error);
  }, [setConnectionError]);

  useEffect(() => {
    const ws = createWSConnection({
      onEdit: handleEdit,
      onStats: handleStats,
      onOpen: handleOpen,
      onClose: handleClose,
      onError: handleError,
    });
    wsRef.current = ws;

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [handleEdit, handleStats, handleOpen, handleClose, handleError]);

  const reconnect = useCallback(() => {
    reconnectWS(
      {
        onEdit: handleEdit,
        onStats: handleStats,
        onOpen: handleOpen,
        onClose: handleClose,
        onError: handleError,
      },
      () => wsRef.current,
      (ws) => {
        wsRef.current = ws;
      }
    );
  }, [handleEdit, handleStats, handleOpen, handleClose, handleError]);

  return { reconnect };
}