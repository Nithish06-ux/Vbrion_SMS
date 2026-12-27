// Principal Dashboard: Executive Command Center with 4 KPIs, 3 Recharts charts, Closure Modal & Sign-off Queue.
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Award, AlertTriangle, IndianRupee, UserCheck, CheckCircle2, X } from 'lucide-react';
import {
  ResponsiveContainer,
  ComposedChart,
  Area,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { PRINCIPAL_CHARTS } from '../../data/mockData.js';

export default function PrincipalDashboard() {
  const navigate = useNavigate();
  const [closureOpen, setClosureOpen] = useState(false);
  const [closureReason, setClosureReason] = useState('Heavy Rain / District Collector Holiday');
  const [closureTriggered, setClosureTriggered] = useState(false);
  const [approvals, setApprovals] = useState([
    { id: 'APP-101', type: 'TC Sign-off', detail: 'Kabir Malhotra (Grade 9-B) — Cleared Library & Fees', status: 'Pending' },
    { id: 'APP-102', type: 'Report Cards', detail: 'Grade 10 Pre-Final Batch (142 Students)', status: 'Pending' },
    { id: 'APP-103', type: 'Leave Override', detail: 'Mrs. Kavitha R. (Physics) — 3-Day Medical Leave', status: 'Pending' },
  ]);

  const handleApprove = (id) => {
    setApprovals((prev) => prev.map((a) => (a.id === id ? { ...a, status: 'Approved' } : a)));
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">Executive Command Center</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              School-wide Academic KPIs, AI Early-Warning Alerts &amp; Final Approvals
            </p>
          </div>
          <button
            onClick={() => setClosureOpen(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-rose-600 to-orange-500 text-white text-xs font-bold shadow-lg hover:opacity-95"
          >
            <AlertTriangle className="w-4 h-4" /> Trigger Emergency School Closure
          </button>
        </div>

        {closureTriggered && (
          <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold flex items-center justify-between">
            <span>Emergency School Closure Broadcast Active: "{closureReason}" — WhatsApp, SMS &amp; App Alerts Sent.</span>
            <button onClick={() => setClosureTriggered(false)} className="underline">Dismiss</button>
          </div>
        )}

        {/* 4 KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="School Attendance Today" value="96.7%" subtitle="1,779 / 1,840 students present" trend="+1.3%" icon={UserCheck} variant="blue" />
          <StatCard title="Term Fee Collection" value="₹3.98 Cr" subtitle="92.5% of ₹4.30 Cr target" trend="+6.1%" icon={IndianRupee} variant="navy" />
          <StatCard title="AI Early-Warning Flags" value="24" subtitle="Students needing advisor check-in" trend="-4 flags" icon={AlertTriangle} variant="cyan" />
          <StatCard title="Pending Final Sign-offs" value={approvals.filter((a) => a.status === 'Pending').length} subtitle="TCs, Report Cards & Leave Overrides" icon={Award} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Attendance & Academic Trend" subtitle="6-month school-wide correlation">
            <ResponsiveContainer width="100%" height={240}>
              <ComposedChart data={PRINCIPAL_CHARTS.attendanceAcademic}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis domain={[70, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Area type="monotone" dataKey="attendance" name="Attendance %" fill="#BAE6FD" stroke="#0EA5E9" />
                <Line type="monotone" dataKey="avgScore" name="Avg Score %" stroke="#1B365D" strokeWidth={2.5} />
              </ComposedChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Fee Collection vs. Target (₹ Lakhs)" subtitle="Term-wise fiscal performance">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={PRINCIPAL_CHARTS.feeVsTarget}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="term" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="collected" name="Collected" fill="#0EA5E9" radius={[6, 6, 0, 0]} />
                <Bar dataKey="target" name="Target" fill="#1B365D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard
            title="At-Risk Students by Grade"
            subtitle="AI early-warning breakdown"
            action={
              <button onClick={() => navigate('/modules/early_warning')} className="text-xs font-semibold text-sky-600 hover:underline">
                View All
              </button>
            }
          >
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={PRINCIPAL_CHARTS.atRiskByGrade}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="grade" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="attendanceRisk" stackId="a" name="Attendance Risk" fill="#38B6FF" />
                <Bar dataKey="academicRisk" stackId="a" name="Academic Risk" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Pending Sign-off Queue */}
        <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
          <h2 className="font-display font-bold text-lg text-[#071F38] mb-4">Pending Final Sign-off Queue</h2>
          <div className="space-y-3">
            {approvals.map((item) => (
              <div key={item.id} className="p-4 rounded-xl bg-[#F0F6FC] border border-blue-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-blue-100 text-blue-700">{item.type}</span>
                  <p className="text-sm font-semibold text-[#071F38] mt-1">{item.detail}</p>
                </div>
                {item.status === 'Pending' ? (
                  <button
                    onClick={() => handleApprove(item.id)}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-sm hover:opacity-95"
                  >
                    <CheckCircle2 className="w-4 h-4" /> Approve &amp; Sign
                  </button>
                ) : (
                  <span className="text-xs font-bold text-emerald-600 flex items-center gap-1">
                    <CheckCircle2 className="w-4 h-4" /> Signed &amp; Approved
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Emergency Closure Modal */}
      {closureOpen && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-blue-100">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-display font-bold text-lg text-[#071F38] flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-rose-600" /> Emergency School Closure
              </h3>
              <button onClick={() => setClosureOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-xs text-slate-600 mb-3">
              This will immediately broadcast multilingual voice &amp; WhatsApp alerts to 1,620 parents, halt bus routes, and shift today&apos;s classes to LMS home-study feeds.
            </p>
            <input
              type="text"
              value={closureReason}
              onChange={(e) => setClosureReason(e.target.value)}
              className="w-full px-3 py-2 text-sm border border-blue-200 rounded-xl bg-[#F0F6FC] mb-4"
            />
            <div className="flex justify-end gap-2">
              <button onClick={() => setClosureOpen(false)} className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:bg-slate-100">
                Cancel
              </button>
              <button
                onClick={() => {
                  setClosureTriggered(true);
                  setClosureOpen(false);
                }}
                className="px-4 py-2 rounded-xl bg-rose-600 text-white text-xs font-bold hover:bg-rose-700"
              >
                Confirm &amp; Broadcast
              </button>
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
