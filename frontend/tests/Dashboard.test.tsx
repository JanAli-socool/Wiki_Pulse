import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import Dashboard from '@/components/Dashboard';
import { useDashboardStore } from '@/store/useDashboardStore';
import { fetchEditsPerMinute, fetchTopPages } from '@/api/client';

vi.mock('@/store/useDashboardStore');
vi.mock('@/api/client');
vi.mock('@/hooks', () => ({
  useWebSocket: () => ({ reconnect: vi.fn() }),
  useDashboardStore: vi.fn(),
  useFilteredEdits: () => [
    {
      id: 1,
      type: 'edit',
      title: 'Test Page 1',
      wiki: 'enwiki',
      user: 'User1',
      is_bot: false,
      comment: 'Test edit',
      timestamp: '2024-01-01T00:00:00Z',
      vandalism: { verdict: 'clean', confidence: 0.9, reason: 'Clean', heuristic_flags: [] },
    },
  ],
}));

describe('Dashboard', () => {
  const mockEdits = [
    {
      id: 1,
      type: 'edit',
      title: 'Test Page 1',
      wiki: 'enwiki',
      user: 'User1',
      is_bot: false,
      comment: 'Test edit',
      timestamp: '2024-01-01T00:00:00Z',
      vandalism: { verdict: 'clean', confidence: 0.9, reason: 'Clean', heuristic_flags: [] },
    },
  ];

  const createMockState = (overrides: any = {}) => ({
    edits: mockEdits,
    editsPerMinute: [],
    topPages: [],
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
    ...overrides,
  });

  beforeEach(() => {
    vi.resetAllMocks();
    (fetchEditsPerMinute as any).mockResolvedValue([{ minute: 1, count: 10 }]);
    (fetchTopPages as any).mockResolvedValue([{ title: 'Page A', wiki: 'enwiki', count: 5 }]);
    const mockState = createMockState({ isConnected: true });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
  });

  it('renders header with title', () => {
    render(<Dashboard />);
    expect(screen.getByText('WikiPulse')).toBeInTheDocument();
  });

  it('shows live indicator when connected', () => {
    render(<Dashboard />);
    expect(screen.getByText('Live')).toBeInTheDocument();
  });

  it('calls fetchEditsPerMinute on mount', () => {
    render(<Dashboard />);
    expect(fetchEditsPerMinute).toHaveBeenCalledWith(10);
  });

  it('calls fetchTopPages on mount', () => {
    render(<Dashboard />);
    expect(fetchTopPages).toHaveBeenCalledWith(5, 10);
  });
});