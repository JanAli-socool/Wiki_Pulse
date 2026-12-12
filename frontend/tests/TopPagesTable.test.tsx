import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import TopPagesTable from '@/components/TopPagesTable';
import { useDashboardStore } from '@/store/useDashboardStore';

vi.mock('@/store/useDashboardStore');

describe('TopPagesTable', () => {
  const createMockState = (topPages: any[] = []) => ({
    edits: [],
    editsPerMinute: [],
    topPages,
    stats: null,
    pulseSummary: null,
    pulseLoading: false,
    pulseError: null,
    filterWiki: '',
    isConnected: true,
    connectionError: null,
    addEdit: vi.fn(),
    setStats: vi.fn(),
    setEditsPerMinute: vi.fn(),
    setTopPages: vi.fn(),
    setPulseSummary: vi.fn(),
    setPulseLoading: vi.fn(),
    setPulseError: vi.fn(),
    setFilterWiki: vi.fn(),
    setConnected: vi.fn(),
    setConnectionError: vi.fn(),
    clearEdits: vi.fn(),
  });

  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('shows waiting message when no data', () => {
    const mockState = createMockState([]);
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<TopPagesTable />);
    expect(screen.getByText('Waiting for data...')).toBeInTheDocument();
  });

  it('renders table with page data', () => {
    const mockState = createMockState([
      { title: 'Page A', wiki: 'enwiki', count: 10 },
      { title: 'Page B', wiki: 'frwiki', count: 5 },
    ]);
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<TopPagesTable />);
    expect(screen.getByText('Top 10 Most-Edited Pages (Last 5 min)')).toBeInTheDocument();
    expect(screen.getByText('Page A')).toBeInTheDocument();
    expect(screen.getByText('Page B')).toBeInTheDocument();
    expect(screen.getByText('enwiki')).toBeInTheDocument();
    expect(screen.getByText('frwiki')).toBeInTheDocument();
    expect(screen.getByText('10')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
  });
});