import { useMemo } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useDashboardStore } from '@/store/useDashboardStore';

export default function EditsPerMinuteChart() {
  const editsPerMinute = useDashboardStore((state) => state.editsPerMinute);

  const chartData = useMemo(() => {
    if (!editsPerMinute.length) return [];
    return editsPerMinute.map((item) => ({
      time: new Date(item.minute * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      edits: item.count,
    }));
  }, [editsPerMinute]);

  if (!chartData.length) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-6 flex items-center justify-center">
        <div className="text-slate-400">Waiting for data...</div>
      </div>
    );
  }

  return (
    <div data-testid="edits-chart" className="bg-white rounded-lg shadow-sm border border-slate-200 p-4">
      <h2 className="text-lg font-semibold text-slate-800 mb-4">Edits per Minute (Last 10 min)</h2>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
            <XAxis
              dataKey="time"
              tick={{ fontSize: 11, fill: '#64748b' }}
              axisLine={{ stroke: '#e2e8f0' }}
              tickLine={false}
            />
            <YAxis
              tick={{ fontSize: 11, fill: '#64748b' }}
              axisLine={false}
              tickLine={false}
              domain={['auto', 'dataMax + 20%']}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#fff',
                border: '1px solid #e2e8f0',
                borderRadius: '6px',
                boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
              }}
              labelStyle={{ color: '#1e293b', fontWeight: 600 }}
              formatter={(value: number) => [value, 'edits']}
            />
            <Line
              type="monotone"
              dataKey="edits"
              stroke="#3b82f6"
              strokeWidth={2}
              dot={{ r: 4, strokeWidth: 2, fill: '#fff', stroke: '#3b82f6' }}
              activeDot={{ r: 6, fill: '#3b82f6' }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}