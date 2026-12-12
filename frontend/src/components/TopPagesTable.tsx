import { useDashboardStore } from '@/store/useDashboardStore';
import type { Wiki } from '@/types';

const WIKI_COLORS: Record<Wiki, string> = {
  enwiki: 'bg-blue-100 text-blue-700',
  frwiki: 'bg-red-100 text-red-700',
  dewiki: 'bg-yellow-100 text-yellow-700',
  eswiki: 'bg-orange-100 text-orange-700',
  commonswiki: 'bg-purple-100 text-purple-700',
  wikidatawiki: 'bg-green-100 text-green-700',
};

export default function TopPagesTable() {
  const topPages = useDashboardStore((state) => state.topPages);

  if (!topPages.length) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 flex items-center justify-center">
        <div className="text-slate-400">Waiting for data...</div>
      </div>
    );
  }

  return (
    <div data-testid="top-pages-table" className="bg-white rounded-lg shadow-sm border border-slate-200 overflow-hidden">
      <div className="p-4 border-b border-slate-200">
        <h2 className="text-lg font-semibold text-slate-800">Top 10 Most-Edited Pages (Last 5 min)</h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Rank</th>
              <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Page</th>
              <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Wiki</th>
              <th className="px-4 py-3 text-right text-xs font-semibold text-slate-500 uppercase tracking-wider pr-4">Edits</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {topPages.map((page, index) => (
              <tr key={`${page.title}-${page.wiki}`} className="hover:bg-slate-50">
                <td className="px-4 py-3 text-slate-600 font-medium">{index + 1}</td>
                <td className="px-4 py-3 text-slate-800 truncate max-w-xs" title={page.title}>{page.title}</td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-0.5 text-xs font-medium rounded ${WIKI_COLORS[page.wiki] || 'bg-slate-100 text-slate-700'}`}>
                    {page.wiki}
                  </span>
                </td>
                <td className="px-4 py-3 text-right text-slate-600 font-medium pr-4">{page.count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}