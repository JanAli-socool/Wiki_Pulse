import { describe, it, expect, vi, beforeEach } from 'vitest';
import { fetchEditsPerMinute, fetchTopPages, fetchPulseSummary } from '@/api/client';

global.fetch = vi.fn();

describe('API client', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('fetchEditsPerMinute returns data', async () => {
    const mockData = { data: [{ minute: 1, count: 10 }] };
    (fetch as any).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockData),
    });

    const result = await fetchEditsPerMinute(10);
    expect(result).toEqual([{ minute: 1, count: 10 }]);
  });

  it('fetchTopPages returns data', async () => {
    const mockData = { data: [{ title: 'Page A', wiki: 'enwiki', count: 5 }] };
    (fetch as any).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockData),
    });

    const result = await fetchTopPages(5, 10);
    expect(result).toEqual([{ title: 'Page A', wiki: 'enwiki', count: 5 }]);
  });

  it('fetchPulseSummary returns summary', async () => {
    const mockData = { summary: 'AI summary here' };
    (fetch as any).mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockData),
    });

    const result = await fetchPulseSummary();
    expect(result).toBe('AI summary here');
  });

  it('throws on non-ok response', async () => {
    (fetch as any).mockResolvedValueOnce({
      ok: false,
      status: 500,
    });

    await expect(fetchEditsPerMinute(10)).rejects.toThrow('Failed to fetch edits per minute');
  });
});