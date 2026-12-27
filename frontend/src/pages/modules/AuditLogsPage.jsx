// Dedicated Audit Logs & Compliance module with role-scoped filtering, severity filters, diff inspector, and CSV export.
import { useState } from 'react';
import {
  FileSearch,
  ShieldCheck,
  AlertTriangle,
  Download,
  Eye,
  X,
  IndianRupee,
  Mic,
  Cpu,
} from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import PermissionBadge from '../../components/common/PermissionBadge.jsx';
import { useAuth } from '../../context/AuthContext.jsx';
import { getPermission, getRawPermission } from '../../config/rbacConfig.js';

const AUDIT_EVENTS = [
  {
    id: 'AUD-9042',
    timestamp: '2026-12-27 18:42:11 IST',
    actor: 'Vikramaditya Nair',
    role: 'ADMIN',
    category: 'RBAC & Auth',
    module: 'tenant_settings',
    action: 'TOGGLED_MODULE_PACK',
    target: 'Tier 4: Smart AI & Voice Pack',
    severity: 'WARNING',
    ip: '103.21.58.14 · Web Portal',
    diff: { before: { ai_voice: false }, after: { ai_voice: true }, tenantId: 'tenant-dps-blr' },
  },
  {
    id: 'AUD-9041',
    timestamp: '2026-12-27 17:15:04 IST',
    actor: 'Dr. Meenakshi Sundaram',
    role: 'PRINCIPAL',
    category: 'Academic & TC',
    module: 'student_lifecycle',
    action: 'SIGNED_TRANSFER_CERTIFICATE',
    target: 'TC-2026-089 · Kabir Malhotra (9-B)',
    severity: 'INFO',
    ip: '103.21.58.19 · Web Portal',
    diff: { before: { status: 'Pending Sign-off' }, after: { status: 'Digitally Signed', clearance: 'All Cleared' } },
  },
  {
    id: 'AUD-9040',
    timestamp: '2026-12-27 16:08:33 IST',
    actor: 'Rajeshwari Iyer',
    role: 'OFFICE_ACCOUNTANT',
    category: 'Financial & Fee',
    module: 'fees',
    action: 'ISSUED_UPI_RECEIPT',
    target: 'RCP-8820 · Diya Sharma (₹15,000)',
    severity: 'INFO',
    ip: '103.21.58.22 · Cashier Desk',
    diff: { amount: '₹15,000', mode: 'UPI / Razorpay', reconciled: true },
  },
  {
    id: 'AUD-9039',
    timestamp: '2026-12-27 14:51:19 IST',
    actor: 'Ananya Deshmukh',
    role: 'HR',
    category: 'Staff & Payroll',
    module: 'hr_payroll',
    action: 'APPROVED_STAFF_LEAVE',
    target: 'LV-42 · Rahul Menon (Dec 30)',
    severity: 'INFO',
    ip: '103.21.58.31 · Web Portal',
    diff: { leaveId: 'LV-42', autoSubstitution: 'Triggered for Grade 8-B PE' },
  },
  {
    id: 'AUD-9038',
    timestamp: '2026-12-27 13:20:45 IST',
    actor: 'Arvind Krishnan',
    role: 'TEACHER',
    category: 'Voice & Emergency',
    module: 'voice_chat',
    action: 'VOICE_NOTE_TRANSCRIBED',
    target: 'Thread #VC-412 (Advisor <-> Karthik Sharma)',
    severity: 'INFO',
    ip: 'Mobile PWA · Proxy Channel',
    diff: { duration: '0:18', transcript: 'Aarav performed well in today’s Math quiz.', phoneExposed: false },
  },
  {
    id: 'AUD-9037',
    timestamp: '2026-12-27 11:05:12 IST',
    actor: 'System Worker (BullMQ)',
    role: 'ADMIN',
    category: 'Hardware & Sync',
    module: 'attendance',
    action: 'OFFLINE_QUEUE_FLUSHED',
    target: 'Bus #4 & Grade 9-A PWA (18 records)',
    severity: 'CRITICAL',
    ip: 'Worker Node #2 · Redis Sync',
    diff: { queuedRecords: 18, synced: 18, failed: 0 },
  },
];

const CATEGORIES = ['All Logs', 'RBAC & Auth', 'Financial & Fee', 'Academic & TC', 'Staff & Payroll', 'Voice & Emergency', 'Hardware & Sync'];

export default function AuditLogsPage() {
  const { user } = useAuth();
  const [category, setCategory] = useState('All Logs');
  const [severity, setSeverity] = useState('ALL');
  const [query, setQuery] = useState('');
  const [selectedLog, setSelectedLog] = useState(null);

  const perm = getPermission(user?.role, 'audit_logs');
  const rawPerm = getRawPermission(user?.role, 'audit_logs');

  // Scope logs based on role restrictions (HR sees staff/leave, Office sees fees/TC/inventory, Admin/Principal see all)
  const roleScopedLogs = AUDIT_EVENTS.filter((log) => {
    if (user?.role === 'HR') return log.category === 'Staff & Payroll';
    if (user?.role === 'OFFICE_ACCOUNTANT') return ['Financial & Fee', 'Academic & TC'].includes(log.category);
    return true;
  });

  const filteredLogs = roleScopedLogs.filter((log) => {
    const matchCat = category === 'All Logs' || log.category === category;
    const matchSev = severity === 'ALL' || log.severity === severity;
    const matchQuery =
      !query ||
      [log.id, log.actor, log.action, log.target, log.module].some((f) =>
        f.toLowerCase().includes(query.toLowerCase())
      );
    return matchCat && matchSev && matchQuery;
  });

  const exportCsv = () => {
    const header = 'ID,Timestamp,Actor,Role,Category,Action,Target,Severity\n';
    const rows = filteredLogs
      .map((l) => `"${l.id}","${l.timestamp}","${l.actor}","${l.role}","${l.category}","${l.action}","${l.target}","${l.severity}"`)
      .join('\n');
    const blob = new Blob([header + rows], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `audit-logs-${user?.tenantId || 'tenant'}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-2xl bg-ocean-gradient text-white flex items-center justify-center shadow-md shrink-0">
              <FileSearch className="w-6 h-6" />
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="font-display font-bold text-xl sm:text-2xl text-[#071F38]">
                  Audit Logs &amp; Compliance Trail
                </h1>
                <PermissionBadge code={perm} rawCode={rawPerm} />
              </div>
              <p className="text-xs text-slate-500 mt-1">
                Immutable tenant-scoped event log · Scoped automatically for {user?.role}
              </p>
            </div>
          </div>

          <button
            onClick={exportCsv}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-md hover:opacity-95"
          >
            <Download className="w-4 h-4" /> Export CSV
          </button>
        </div>

        {/* 4 KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Events (24h)" value={roleScopedLogs.length} subtitle="Immutable tenantId trail" icon={ShieldCheck} variant="blue" />
          <StatCard title="RBAC & Security" value="1" subtitle="Module pack & role changes" icon={AlertTriangle} variant="navy" />
          <StatCard title="Financial Audits" value="₹15,000" subtitle="UPI & receipt reconciliations" icon={IndianRupee} variant="cyan" />
          <StatCard title="Voice & Sync Logs" value="2" subtitle="Auto-transcribed & PWA flush" icon={user?.role === 'PRINCIPAL' ? Mic : Cpu} variant="indigo" />
        </div>

        {/* Filters */}
        <div className="bg-white rounded-2xl border border-blue-100 p-4 shadow-blue-card space-y-3">
          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setCategory(cat)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition ${
                  category === cat
                    ? 'bg-ocean-gradient text-white shadow-sm'
                    : 'bg-[#F0F6FC] text-[#1B365D] hover:bg-blue-100'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search by actor, action, ID, or target..."
              className="flex-1 px-3 py-2 text-xs bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
            />
            <select
              value={severity}
              onChange={(e) => setSeverity(e.target.value)}
              className="px-3 py-2 text-xs font-semibold bg-[#F0F6FC] border border-blue-100 rounded-xl text-[#071F38]"
            >
              <option value="ALL">All Severities</option>
              <option value="INFO">INFO</option>
              <option value="WARNING">WARNING</option>
              <option value="CRITICAL">CRITICAL</option>
            </select>
          </div>
        </div>

        {/* Logs Table */}
        <div className="bg-white rounded-2xl border border-blue-100 shadow-blue-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-[#F0F6FC] text-slate-600 text-xs uppercase tracking-wider">
                  <th className="px-4 py-3 font-semibold">Log ID &amp; Time</th>
                  <th className="px-4 py-3 font-semibold">Actor &amp; Role</th>
                  <th className="px-4 py-3 font-semibold">Action &amp; Target</th>
                  <th className="px-4 py-3 font-semibold">Severity</th>
                  <th className="px-4 py-3 font-semibold text-right">Payload</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-xs">
                {filteredLogs.map((log) => (
                  <tr key={log.id} className="hover:bg-sky-50/50">
                    <td className="px-4 py-3 whitespace-nowrap">
                      <div className="font-bold text-[#071F38]">{log.id}</div>
                      <div className="text-[11px] text-slate-500">{log.timestamp}</div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <div className="font-semibold text-[#071F38]">{log.actor}</div>
                      <div className="text-[11px] text-sky-600 font-semibold">{log.role} · {log.ip}</div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="font-bold text-[#1B365D]">{log.action}</div>
                      <div className="text-[11px] text-slate-600">{log.target}</div>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                          log.severity === 'CRITICAL'
                            ? 'bg-rose-100 text-rose-700'
                            : log.severity === 'WARNING'
                            ? 'bg-amber-100 text-amber-800'
                            : 'bg-sky-100 text-sky-700'
                        }`}
                      >
                        {log.severity}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right whitespace-nowrap">
                      <button
                        onClick={() => setSelectedLog(log)}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-[#F0F6FC] hover:bg-blue-100 text-[#1B365D] font-semibold"
                      >
                        <Eye className="w-3.5 h-3.5" /> Inspect
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Payload Diff Modal */}
      {selectedLog && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-blue-100">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-display font-bold text-base text-[#071F38]">
                Audit Event Payload · {selectedLog.id}
              </h3>
              <button onClick={() => setSelectedLog(null)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-xs text-slate-600 mb-3">
              {selectedLog.action} by <strong>{selectedLog.actor}</strong> ({selectedLog.role})
            </p>
            <pre className="p-4 rounded-xl bg-[#071F38] text-[#29D8FF] text-xs overflow-x-auto">
              {JSON.stringify(selectedLog.diff, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
