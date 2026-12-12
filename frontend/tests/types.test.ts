import { describe, it, expect } from 'vitest';
import type { EditView, StatsSnapshot, EditsPerMinute, PageEditCount, Wiki, VerdictType } from '@/types';

describe('Type definitions', () => {
  it('should allow valid EditView', () => {
    const edit: EditView = {
      id: 1,
      type: 'edit',
      title: 'Test Page',
      wiki: 'enwiki',
      user: 'TestUser',
      is_bot: false,
      comment: 'Test edit',
      timestamp: '2024-01-01T00:00:00Z',
      vandalism: {
        verdict: 'clean',
        confidence: 0.9,
        reason: 'Clean edit',
        heuristic_flags: [],
      },
      length_delta: 100,
    };
    expect(edit.id).toBe(1);
  });

  it('should allow valid StatsSnapshot', () => {
    const stats: StatsSnapshot = {
      edits_per_minute: [[1700000000, 10], [1700000060, 15]],
      top_pages: [['Page A', 'enwiki', 5], ['Page B', 'frwiki', 3]],
      timestamp: '2024-01-01T00:00:00Z',
    };
    expect(stats.edits_per_minute.length).toBe(2);
  });

  it('should allow valid wiki types', () => {
    const wikis: Wiki[] = ['enwiki', 'frwiki', 'dewiki', 'eswiki', 'commonswiki', 'wikidatawiki'];
    expect(wikis).toHaveLength(6);
  });

  it('should allow valid verdict types', () => {
    const verdicts: VerdictType[] = ['clean', 'suspicious', 'vandalism'];
    expect(verdicts).toHaveLength(3);
  });
});