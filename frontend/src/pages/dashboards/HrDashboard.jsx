// HR Dashboard: Staff & Payroll Hub with 4 KPIs, 3 Recharts charts, Leave Approval Queue & Payroll Readiness.
import { useState } from 'react';
import { Briefcase, Users, CalendarOff, IndianRupee, Check, X } from 'lucide-react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  AreaChart,
  Area,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { HR_CHARTS } from '../../data/mockData.js';

export default function HrDashboard() {
  const [leaves, setLeaves] = useState([
    { id: 'LV-41', staff: 'Smt. Lakshmi Narayan (Math)', dates: 'Dec 28 – Dec 29', reason: 'Family Function', status: 'Pending' },
    { id: 'LV-42', staff: 'Rahul Menon (Sports Coach)', dates: 'Dec 30', reason: 'District Meet Duty', status: 'Pending' },
    { id: 'LV-43', staff: 'Pooja Bhatia (English)', dates: 'Dec 28', reason: 'Medical Checkup', status: 'Pending' },
  ]);

  const updateLeave = (id, status) => {
    setLeaves((prev) => prev.map((l) => (l.id === id ? { ...l, status } : l)));
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="font-display font-bold text-2xl text-[#071F38]">Staff &amp; Payroll Hub</h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Biometric Staff Attendance, Leave Approvals &amp; Monthly Payroll Preparation
          </p>
        </div>

        {/* 4 KPIs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Total Active Staff" value="146" subtitle="118 Teaching · 28 Non-Teaching" icon={Users} variant="blue" />
          <StatCard title="Biometric Present" value="132" subtitle="90.4% checked in before 8:30 AM" trend="+2.1%" icon={Briefcase} variant="navy" />
          <StatCard title="Pending Leave Requests" value={leaves.filter((l) => l.status === 'Pending').length} subtitle="Auto-triggers substitution" icon={CalendarOff} variant="cyan" />
          <StatCard title="Dec Payroll Cycle" value="₹46.5 L" subtitle="94% attendance & TDS verified" icon={IndianRupee} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Daily Staff Attendance" subtitle="Biometric terminal sync">
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={HR_CHARTS.staffAttendance} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {HR_CHARTS.staffAttendance.map((e) => (
                    <Cell key={e.name} fill={e.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Leave Requests by Dept" subtitle="Current month breakdown">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={HR_CHARTS.leaveByDept}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="dept" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="requests" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Monthly Payroll Trend (₹ Lakhs)" subtitle="Net payout vs deductions">
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={HR_CHARTS.payrollTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="netPayLakhs" name="Net Payout" stroke="#0EA5E9" fill="#BAE6FD" />
                <Area type="monotone" dataKey="deductionsLakhs" name="PF/TDS" stroke="#1B365D" fill="#CBD5E1" />
              </AreaChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Leave Approval Queue & Payroll Progress */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="lg:col-span-2 bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
            <h2 className="font-display font-bold text-lg text-[#071F38] mb-4">Staff Leave Approval Queue</h2>
            <div className="space-y-3">
              {leaves.map((lv) => (
                <div key={lv.id} className="p-4 rounded-xl bg-[#F0F6FC] border border-blue-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <div className="text-sm font-bold text-[#071F38]">{lv.staff}</div>
                    <div className="text-xs text-slate-600">{lv.dates} · {lv.reason}</div>
                  </div>
                  {lv.status === 'Pending' ? (
                    <div className="flex items-center gap-2">
                      <button onClick={() => updateLeave(lv.id, 'Approved')} className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700">
                        <Check className="w-3.5 h-3.5" /> Approve
                      </button>
                      <button onClick={() => updateLeave(lv.id, 'Rejected')} className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-rose-100 text-rose-700 text-xs font-semibold hover:bg-rose-200">
                        <X className="w-3.5 h-3.5" /> Reject
                      </button>
                    </div>
                  ) : (
                    <span className={`text-xs font-bold ${lv.status === 'Approved' ? 'text-emerald-600' : 'text-rose-600'}`}>
                      {lv.status}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card flex flex-col justify-between">
            <div>
              <h2 className="font-display font-bold text-lg text-[#071F38]">Payroll Readiness</h2>
              <p className="text-xs text-slate-500 mt-1">December 2026 Pay Slip Batch</p>
              <div className="mt-6">
                <div className="flex justify-between text-xs font-bold text-[#071F38] mb-2">
                  <span>Verification Progress</span>
                  <span>94%</span>
                </div>
                <div className="w-full h-3 rounded-full bg-blue-100 overflow-hidden">
                  <div className="h-full w-[94%] bg-ocean-gradient rounded-full" />
                </div>
              </div>
              <ul className="mt-5 space-y-2 text-xs text-slate-600">
                <li>✓ 146 Biometric logs synced</li>
                <li>✓ PF &amp; TDS slabs computed</li>
                <li>• 3 pending leave adjustments</li>
              </ul>
            </div>
            <button className="mt-6 w-full py-2.5 rounded-xl bg-ocean-gradient text-white text-xs font-bold shadow-md hover:opacity-95">
              Generate December Pay Slips
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
