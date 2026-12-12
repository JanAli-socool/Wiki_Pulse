import { useEffect } from 'react';
import { fetchEditsPerMinute, fetchTopPages } from '@/api/client';
import { useDashboardStore } from '@/store/useDashboardStore';
import { useWebSocket } from '@/hooks';
import LiveFeed from './LiveFeed';
import EditsPerMinuteChart from './EditsPerMinuteChart';
import TopPagesTable from './TopPagesTable';
import PulseSummary from './PulseSummary';
import ConnectionStatus from './ConnectionStatus';

export default function Dashboard() {
  const { setEditsPerMinute, setTopPages, isConnected } = useDashboardStore();
  const { reconnect } = useWebSocket();

  useEffect(() => {
    const loadInitialData = async () => {
      try {
        const [eps, top] = await Promise.all([
          fetchEditsPerMinute(10),
          fetchTopPages(5, 10),
        ]);
        setEditsPerMinute(eps);
        setTopPages(top);
      } catch (error) {
        console.error('Failed to load initial data:', error);
      }
    };
    loadInitialData();
  }, [setEditsPerMinute, setTopPages]);

  useEffect(() => {
    if (!isConnected) {
      const timer = setTimeout(reconnect, 2000);
      return () => clearTimeout(timer);
    }
  }, [isConnected, reconnect]);

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <svg className="w-8 h-8 text-blue-600" fill="currentColor" viewBox="0 0 24 24">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
              </svg>
              <h1 className="text-xl font-bold text-slate-800">WikiPulse</h1>
            </div>
            <ConnectionStatus onReconnect={reconnect} />
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <EditsPerMinuteChart />
            <LiveFeed />
          </div>
          <div className="space-y-6">
            <TopPagesTable />
            <PulseSummary />
          </div>
        </div>
      </main>
    </div>
  );
}