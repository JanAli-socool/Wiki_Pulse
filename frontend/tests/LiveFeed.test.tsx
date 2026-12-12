import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import LiveFeed from '@/components/LiveFeed';
import { useDashboardStore } from '@/hooks';

const createMockEdits = () => [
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
  {
    id: 2,
    type: 'new',
    title: 'Test Page 2',
    wiki: 'frwiki',
    user: 'User2',
    is_bot: true,
    comment: 'New page',
    timestamp: '2024-01-01T00:00:01Z',
    vandalism: { verdict: 'suspicious', confidence: 0.7, reason: 'Mass deletion', heuristic_flags: ['mass_deletion'], is_flagged: true },
    length_delta: -5000,
  },
];

vi.mock('@/hooks', () => ({
  useDashboardStore: vi.fn(),
  useFilteredEdits: () => createMockEdits(),
}));

describe('LiveFeed', () => {
  const mockState = {
    edits: createMockEdits(),
    filterWiki: '',
    editsPerMinute: [],
    topPages: [],
    stats: null,
    pulseSummary: null,
    pulseLoading: false,
    pulseError: null,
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
  };

  beforeEach(() => {
    vi.resetAllMocks();
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
  });

  it('renders feed title', () => {
    render(<LiveFeed />);
    expect(screen.getByText('Live Feed')).toBeInTheDocument();
  });

  it('renders edit items', () => {
    render(<LiveFeed />);
    expect(screen.getByText('Test Page 1')).toBeInTheDocument();
    expect(screen.getByText('Test Page 2')).toBeInTheDocument();
  });

  it('shows wiki filter dropdown', () => {
    render(<LiveFeed />);
    expect(screen.getByRole('combobox')).toBeInTheDocument();
  });

  it('shows bot badge', () => {
    render(<LiveFeed />);
    expect(screen.getByText('🤖 Bot')).toBeInTheDocument();
  });

  it('shows vandalism flag', () => {
    render(<LiveFeed />);
    expect(screen.getByText('🚩 suspicious')).toBeInTheDocument();
  });

  it('shows vandalism reason', () => {
    render(<LiveFeed />);
    expect(screen.getByText('Reason: Mass deletion')).toBeInTheDocument();
  });
});