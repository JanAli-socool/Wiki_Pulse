import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import EditsPerMinuteChart from '@/components/EditsPerMinuteChart';
import { useDashboardStore } from '@/store/useDashboardStore';

vi.mock('@/store/useDashboardStore');

describe('EditsPerMinuteChart', () => {
  const createMockState = (editsPerMinute: any[] = []) => ({
    edits: [],
    editsPerMinute,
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
    render(<EditsPerMinuteChart />);
    expect(screen.getByText('Waiting for data...')).toBeInTheDocument();
  });

  it('renders chart title when data exists', () => {
    const mockState = createMockState([{ minute: 1700000000, count: 10 }]);
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<EditsPerMinuteChart />);
    expect(screen.getByText('Edits per Minute (Last 10 min)')).toBeInTheDocument();
  });
});