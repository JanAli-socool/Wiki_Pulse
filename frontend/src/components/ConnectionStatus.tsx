import { useDashboardStore } from '@/store/useDashboardStore';

export default function ConnectionStatus({ onReconnect }: { onReconnect: () => void }) {
  const { isConnected, connectionError } = useDashboardStore();

  return (
    <div className="flex items-center gap-2">
      <span
        className={`w-2.5 h-2.5 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}
        title={isConnected ? 'Connected' : 'Disconnected'}
      />
      <span className="text-sm text-slate-600">{isConnected ? 'Live' : 'Disconnected'}</span>
      {!isConnected && connectionError && (
        <button
          onClick={onReconnect}
          className="text-xs text-blue-600 hover:underline"
        >
          Reconnect
        </button>
      )}
    </div>
  );
}