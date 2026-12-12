import { FixedSizeList as List } from 'react-window';
import { useDashboardStore, useFilteredEdits } from '@/hooks';
import type { EditView, Wiki } from '@/types';

const WIKIS: Wiki[] = ['enwiki', 'frwiki', 'dewiki', 'eswiki', 'commonswiki', 'wikidatawiki'];

const ROW_HEIGHT = 72;
const ITEM_COUNT = 500;

function EditRow({ index, style, data }: { index: number; style: React.CSSProperties; data: EditView[] }) {
  const edit = data[index];
  if (!edit) return null;

  const vandalism = edit.vandalism;
  const isFlagged = vandalism ? vandalism.verdict !== 'clean' : false;

  return (
    <div style={style} className={`flex items-start gap-3 p-3 border-b border-slate-100 hover:bg-slate-50 ${isFlagged ? 'bg-amber-50 border-l-4 border-amber-400' : ''}`}>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="font-medium text-slate-800 truncate">{edit.title}</span>
          <span className="px-1.5 py-0.5 text-xs font-medium rounded bg-slate-100 text-slate-600">{edit.wiki}</span>
          {edit.is_bot && <span className="px-1.5 py-0.5 text-xs font-medium rounded bg-purple-100 text-purple-700">🤖 Bot</span>}
          {isFlagged && (
            <span className="px-1.5 py-0.5 text-xs font-medium rounded bg-red-100 text-red-700 flex items-center gap-1">
              🚩 {vandalism?.verdict}
            </span>
          )}
        </div>
        <div className="flex items-center gap-2 text-sm text-slate-500 mt-1">
          <span>by {edit.user}</span>
          <span>•</span>
          <span>{new Date(edit.timestamp).toLocaleTimeString()}</span>
          {edit.length_delta !== undefined && edit.length_delta !== null && (
            <>
              <span>•</span>
              <span className={edit.length_delta < 0 ? 'text-red-600' : 'text-green-600'}>
                {edit.length_delta > 0 ? '+' : ''}{edit.length_delta} bytes
              </span>
            </>
          )}
        </div>
        {edit.comment && (
          <div className="mt-1 text-sm text-slate-600 italic truncate">{edit.comment}</div>
        )}
        {isFlagged && vandalism?.reason && (
          <div className="mt-1 text-xs text-red-600 bg-red-50 px-2 py-1 rounded">
            Reason: {vandalism.reason}
            {vandalism.llm_reason && <span className="ml-2">(LLM: {vandalism.llm_reason})</span>}
          </div>
        )}
      </div>
    </div>
  );
}

export default function LiveFeed() {
  const edits = useFilteredEdits();
  const filterWiki = useDashboardStore((state) => state.filterWiki);
  const setFilterWiki = useDashboardStore((state) => state.setFilterWiki);

  return (
    <div data-testid="live-feed" className="bg-white rounded-lg shadow-sm border border-slate-200 h-full flex flex-col">
      <div className="p-4 border-b border-slate-200 flex items-center gap-4 flex-wrap">
        <h2 className="text-lg font-semibold text-slate-800">Live Feed</h2>
        <select
          aria-label="Filter by wiki"
          value={filterWiki}
          onChange={(e) => setFilterWiki(e.target.value as Wiki | '')}
          className="px-3 py-1.5 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">All Wikis</option>
          {WIKIS.map((wiki) => (
            <option key={wiki} value={wiki}>{wiki}</option>
          ))}
        </select>
        <span className="text-sm text-slate-500 ml-auto">{edits.length} edits</span>
      </div>

      <div className="flex-1 overflow-hidden">
        {edits.length === 0 ? (
          <div className="flex items-center justify-center h-full text-slate-400">
            No edits yet. Waiting for stream...
          </div>
        ) : (
          <List
            height={400}
            itemCount={Math.min(edits.length, ITEM_COUNT)}
            itemSize={ROW_HEIGHT}
            width="100%"
            itemData={edits}
          >
            {EditRow}
          </List>
        )}
      </div>
    </div>
  );
}