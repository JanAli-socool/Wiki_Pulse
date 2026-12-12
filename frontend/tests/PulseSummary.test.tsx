import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import PulseSummary from '@/components/PulseSummary';
import { useDashboardStore } from '@/store/useDashboardStore';
import { fetchPulseSummary } from '@/api/client';

vi.mock('@/store/useDashboardStore');
vi.mock('@/api/client');

describe('PulseSummary', () => {
  const createMockState = (overrides: any = {}) => ({
    edits: [],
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
    (fetchPulseSummary as any).mockResolvedValue('AI generated summary');
  });

  it('shows placeholder when no summary', () => {
    const mockState = createMockState({ pulseSummary: null, pulseLoading: false, pulseError: null });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<PulseSummary />);
    expect(screen.getByText('Click "Refresh" to generate an AI summary of current trends.')).toBeInTheDocument();
  });

  it('shows summary when available', () => {
    const mockState = createMockState({ pulseSummary: 'Test summary', pulseLoading: false, pulseError: null });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<PulseSummary />);
    expect(screen.getByText('Test summary')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    const mockState = createMockState({ pulseSummary: null, pulseLoading: true, pulseError: null });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<PulseSummary />);
    expect(screen.getByText('Generating...')).toBeInTheDocument();
  });

  it('shows error message', () => {
    const mockState = createMockState({ pulseSummary: null, pulseLoading: false, pulseError: 'API failed' });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<PulseSummary />);
    expect(screen.getByText('Error: API failed')).toBeInTheDocument();
  });

  it('calls fetchPulseSummary on refresh click', async () => {
    const mockState = createMockState({ pulseSummary: null, pulseLoading: false, pulseError: null });
    (useDashboardStore as any).mockImplementation((selector?: (state: any) => any) => {
      if (!selector) return mockState;
      return selector(mockState);
    });
    render(<PulseSummary />);
    fireEvent.click(screen.getByText('Refresh'));
    expect(fetchPulseSummary).toHaveBeenCalledTimes(1);
  });
});