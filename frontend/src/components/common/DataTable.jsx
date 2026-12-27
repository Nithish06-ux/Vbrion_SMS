// Reusable searchable data table component with clean empty states.
import { useState } from 'react';
import { Search, Inbox } from 'lucide-react';

export default function DataTable({ columns, data = [], searchPlaceholder = 'Search records...' }) {
  const [query, setQuery] = useState('');

  const filtered = data.filter((row) =>
    Object.values(row).some((val) =>
      String(val ?? '').toLowerCase().includes(query.toLowerCase())
    )
  );

  return (
    <div className="bg-white rounded-2xl border border-blue-100 shadow-blue-card overflow-hidden">
      <div className="p-4 border-b border-blue-50 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={searchPlaceholder}
            className="w-full pl-9 pr-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
          />
        </div>
        <span className="text-xs font-medium text-slate-500">
          Showing {filtered.length} of {data.length} records
        </span>
      </div>

      {filtered.length === 0 ? (
        <div className="py-12 flex flex-col items-center justify-center text-slate-400">
          <Inbox className="w-10 h-10 mb-2 text-blue-200" />
          <p className="text-sm font-medium text-slate-600">No matching records found</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-[#F0F6FC] text-slate-600 text-xs uppercase tracking-wider">
                {columns.map((col) => (
                  <th key={col.key} className="px-4 py-3 font-semibold">
                    {col.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-sm">
              {filtered.map((row, idx) => (
                <tr key={idx} className="hover:bg-sky-50/50 transition-colors">
                  {columns.map((col) => (
                    <td key={col.key} className="px-4 py-3 text-slate-700 whitespace-nowrap">
                      {col.render ? col.render(row[col.key], row) : row[col.key]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
