import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { EditView, StatsSnapshot, EditsPerMinute, PageEditCount, Wiki } from '@/types';

interface DashboardState {
  edits: EditView[];
  stats: StatsSnapshot | null;
  editsPerMinute: EditsPerMinute[];
  topPages: PageEditCount[];
  pulseSummary: string | null;
  pulseLoading: boolean;
  pulseError: string | null;
  filterWiki: Wiki | '';
  isConnected: boolean;
  connectionError: string | null;

  addEdit: (edit: EditView) => void;
  setStats: (stats: StatsSnapshot) => void;
  setEditsPerMinute: (data: EditsPerMinute[]) => void;
  setTopPages: (data: PageEditCount[]) => void;
  setPulseSummary: (summary: string) => void;
  setPulseLoading: (loading: boolean) => void;
  setPulseError: (error: string | null) => void;
  setFilterWiki: (wiki: Wiki | '') => void;
  setConnected: (connected: boolean) => void;
  setConnectionError: (error: string | null) => void;
  clearEdits: () => void;
}

const MAX_EDITS = 500;

export const useDashboardStore = create<DashboardState>()(
  persist(
    (set) => ({
      edits: [],
      stats: null,
      editsPerMinute: [],
      topPages: [],
      pulseSummary: null,
      pulseLoading: false,
      pulseError: null,
      filterWiki: '',
      isConnected: false,
      connectionError: null,

      addEdit: (edit) =>
        set((state) => ({
          edits: [edit, ...state.edits].slice(0, MAX_EDITS),
        })),

      setStats: (stats) =>
        set({
          stats,
          editsPerMinute: stats.edits_per_minute.map(([minute, count]) => ({ minute, count })),
          topPages: stats.top_pages.map(([title, wiki, count]) => ({ title, wiki, count })),
        }),

      setEditsPerMinute: (data) => set({ editsPerMinute: data }),
      setTopPages: (data) => set({ topPages: data }),

      setPulseSummary: (summary) => set({ pulseSummary: summary, pulseError: null }),
      setPulseLoading: (loading) => set({ pulseLoading: loading }),
      setPulseError: (error) => set({ pulseError: error }),

      setFilterWiki: (wiki) => set({ filterWiki: wiki }),

      setConnected: (connected) =>
        set((state) => ({
          isConnected: connected,
          connectionError: connected ? null : state.connectionError,
        })),

      setConnectionError: (error) => set({ connectionError: error }),

      clearEdits: () => set({ edits: [] }),
    }),
    {
      name: 'wikipulse-dashboard',
      partialize: (state) => ({ filterWiki: state.filterWiki }),
    }
  )
);

export const useFilteredEdits = () => {
  const { edits, filterWiki } = useDashboardStore();
  if (!filterWiki) return edits;
  return edits.filter((edit) => edit.wiki === filterWiki);
};