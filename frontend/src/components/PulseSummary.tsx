import { useCallback } from 'react';
import { useDashboardStore } from '@/store/useDashboardStore';
import { fetchPulseSummary } from '@/api/client';

export default function PulseSummary() {
  const { pulseSummary, pulseLoading, pulseError, setPulseSummary, setPulseLoading, setPulseError } = useDashboardStore();

  const handleRefresh = useCallback(async () => {
    setPulseLoading(true);
    setPulseError(null);
    try {
      const summary = await fetchPulseSummary();
      setPulseSummary(summary);
    } catch (error) {
      setPulseError(error instanceof Error ? error.message : 'Failed to fetch pulse summary');
    } finally {
      setPulseLoading(false);
    }
  }, [setPulseSummary, setPulseLoading, setPulseError]);

  return (
    <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-4">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-lg font-semibold text-slate-800">📈 Pulse Summary</h2>
        <button
          onClick={handleRefresh}
          disabled={pulseLoading}
          className="px-3 py-1.5 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {pulseLoading ? 'Generating...' : 'Refresh'}
        </button>
      </div>

      {pulseError && (
        <div className="mb-3 p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm">
          Error: {pulseError}
        </div>
      )}

      <div className="prose prose-sm max-w-none text-slate-700 min-h-[80px]">
        {pulseSummary ? (
          <p>{pulseSummary}</p>
        ) : (
          <p className="text-slate-400 italic">Click "Refresh" to generate an AI summary of current trends.</p>
        )}
      </div>

      <div className="mt-3 text-xs text-slate-400">
        Based on top edited pages in the last 5 minutes. Cached for 30 seconds.
      </div>
    </div>
  );
}