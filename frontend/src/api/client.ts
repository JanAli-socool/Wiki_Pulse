import type { EditView, StatsSnapshot, EditsPerMinute, PageEditCount } from '@/types';

const API_BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '');

function getWebSocketUrl(): string {
  if (import.meta.env.VITE_WS_URL) {
    return import.meta.env.VITE_WS_URL;
  }

  const apiUrl = import.meta.env.VITE_API_URL;
  if (apiUrl) {
    const url = new URL(apiUrl);
    url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
    url.pathname = '/ws';
    url.search = '';
    url.hash = '';
    return url.toString();
  }

  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${window.location.host}/ws`;
}

export async function fetchEditsPerMinute(minutes = 10): Promise<EditsPerMinute[]> {
  const res = await fetch(`${API_BASE}/stats/edits-per-minute?minutes=${minutes}`);
  if (!res.ok) throw new Error('Failed to fetch edits per minute');
  const data = await res.json();
  return data.data;
}

export async function fetchTopPages(windowMinutes = 5, limit = 10): Promise<PageEditCount[]> {
  const res = await fetch(`${API_BASE}/stats/top-pages?window_minutes=${windowMinutes}&limit=${limit}`);
  if (!res.ok) throw new Error('Failed to fetch top pages');
  const data = await res.json();
  return data.data;
}

export async function fetchPulseSummary(): Promise<string> {
  const res = await fetch(`${API_BASE}/ai/pulse`);
  if (!res.ok) throw new Error('Failed to fetch pulse summary');
  const data = await res.json();
  return data.summary;
}

export async function fetchHealth(): Promise<{ status: string; clients: number }> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error('Health check failed');
  return res.json();
}

export type WSCallbacks = {
  onEdit?: (edit: EditView) => void;
  onStats?: (stats: StatsSnapshot) => void;
  onError?: (error: Event) => void;
  onClose?: () => void;
  onOpen?: () => void;
};

export function createWSConnection(callbacks: WSCallbacks): WebSocket {
  const ws = new WebSocket(getWebSocketUrl());

  ws.onopen = () => {
    callbacks.onOpen?.();
  };

  ws.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);
      if (message.type === 'edit' && callbacks.onEdit) {
        callbacks.onEdit(message.data);
      } else if (message.type === 'stats' && callbacks.onStats) {
        callbacks.onStats(message.data);
      }
    } catch (e) {
      console.error('Failed to parse WS message:', e);
    }
  };

  ws.onerror = (error) => {
    callbacks.onError?.(error);
  };

  ws.onclose = () => {
    callbacks.onClose?.();
  };

  return ws;
}

export function reconnectWS(
  callbacks: WSCallbacks,
  getCurrentWS: () => WebSocket | null,
  setWS: (ws: WebSocket | null) => void,
  maxRetries = 5,
  baseDelay = 1000
): void {
  const currentWS = getCurrentWS();
  if (currentWS && (currentWS.readyState === WebSocket.OPEN || currentWS.readyState === WebSocket.CONNECTING)) {
    return;
  }

  let retries = 0;
  const attemptConnect = () => {
    const ws = createWSConnection({
      ...callbacks,
      onClose: () => {
        callbacks.onClose?.();
        if (retries < maxRetries) {
          retries++;
          const delay = baseDelay * Math.pow(2, retries - 1);
          setTimeout(attemptConnect, delay);
        }
      },
    });
    setWS(ws);
  };

  attemptConnect();
}