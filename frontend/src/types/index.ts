export type EditType = 'edit' | 'new' | 'log' | 'categorize' | 'external';
export type Wiki = 'enwiki' | 'frwiki' | 'dewiki' | 'eswiki' | 'commonswiki' | 'wikidatawiki';

export interface User {
  name: string;
  is_bot: boolean;
}

export interface EditEvent {
  id: number;
  type: EditType;
  title: string;
  wiki: Wiki;
  user: User;
  comment: string;
  timestamp: string;
  server_url: string;
  length?: { old?: number; new?: number };
  revision?: { old?: number; new?: number };
  namespace: number;
}

export type VerdictType = 'clean' | 'suspicious' | 'vandalism';

export interface VandalismVerdict {
  verdict: VerdictType;
  confidence: number;
  reason: string;
  heuristic_flags: string[];
  llm_reason?: string;
  revision_id?: number;
}

export interface HeuristicResult {
  is_suspicious: boolean;
  confidence: number;
  flags: string[];
}

export interface EditView {
  id: number;
  type: EditType;
  title: string;
  wiki: Wiki;
  user: string;
  is_bot: boolean;
  comment: string;
  timestamp: string;
  vandalism?: VandalismVerdict;
  length_delta?: number;
}

export interface EditsPerMinute {
  minute: number;
  count: number;
}

export interface PageEditCount {
  title: string;
  wiki: Wiki;
  count: number;
}

export interface StatsSnapshot {
  edits_per_minute: [number, number][];
  top_pages: [string, Wiki, number][];
  timestamp: string;
}

export interface PulseSummary {
  summary: string;
  generated_at: string;
  top_pages_count: number;
  edits_in_window: number;
  window_minutes: number;
}

export interface WSMessage {
  type: 'edit' | 'stats';
  data: EditView | StatsSnapshot;
}