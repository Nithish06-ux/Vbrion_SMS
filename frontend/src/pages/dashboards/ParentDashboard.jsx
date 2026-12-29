// Parent Dashboard: Family Care & Safety Portal with multi-child context, 3 charts, UPI Pay, Leave & Voice Notice.
import { useState } from 'react';
import { Bus, IndianRupee, CalendarCheck, Volume2, AlertCircle, Play, Pause } from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { useAuth } from '../../context/AuthContext.jsx';
import { PARENT_CHARTS } from '../../data/mockData.js';

export default function ParentDashboard() {
  const { selectedChild: child } = useAuth();
  const [feePaid, setFeePaid] = useState(false);
  const [leaveSubmitted, setLeaveSubmitted] = useState(false);
  const [playingLang, setPlayingLang] = useState(null);

  if (!child) return <DashboardLayout><p>No linked student available.</p></DashboardLayout>;
  const selectedChild = { ...child, attendanceRate: '96.4%', busRoute: 'Sample route', pendingFee: 18500 };
  return (
    <DashboardLayout>
      <p className="mb-4 text-sm text-slate-600">The child identity is verified. Charts, balances, bus tracking and actions below use demonstration data.</p>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">Family Care &amp; Safety Portal</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Viewing: <span className="font-bold text-sky-700">{selectedChild.name}</span> · {selectedChild.grade} · Roll {selectedChild.rollNo}
            </p>
          </div>
          <button
            onClick={() => setLeaveSubmitted(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-orange-500 text-white text-xs font-bold shadow-md hover:opacity-95"
          >
            <AlertCircle className="w-4 h-4" /> One-Touch Emergency Leave
          </button>
        </div>

        {leaveSubmitted && (
          <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold flex justify-between">
            <span>Emergency sick leave sent for {selectedChild.name}. Class Advisor, Infirmary &amp; {selectedChild.busRoute} driver notified.</span>
            <button onClick={() => setLeaveSubmitted(false)} className="underline">Dismiss</button>
          </div>
        )}

        {/* 4 KPIs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Child Attendance" value={selectedChild.attendanceRate} subtitle="Checked in at 8:12 AM" icon={CalendarCheck} variant="blue" />
          <StatCard title="School Bus GPS" value="1.2 km Away" subtitle={`${selectedChild.busRoute} · ETA 6m`} icon={Bus} variant="navy" />
          <StatCard
            title="Pending Fee (UPI)"
            value={feePaid || selectedChild.pendingFee === 0 ? '₹0' : `₹${selectedChild.pendingFee.toLocaleString('en-IN')}`}
            subtitle={feePaid || selectedChild.pendingFee === 0 ? 'All terms paid' : 'Term 3 due Dec 31'}
            icon={IndianRupee}
            variant="cyan"
          />
          <StatCard title="Voice Notices" value="EN · TA · HI" subtitle="Tap below to listen" icon={Volume2} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Term-wise Grade Trend" subtitle={`${selectedChild.name}'s academic progression`}>
            <ResponsiveContainer width="100%" height={240}>
              <LineChart data={PARENT_CHARTS.gradeTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="term" tick={{ fontSize: 11 }} />
                <YAxis domain={[70, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Line type="monotone" dataKey="percentage" stroke="#0EA5E9" strokeWidth={3} dot={{ r: 5, fill: '#1B365D' }} />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Attendance Overview" subtitle="Academic year 2026–27">
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={PARENT_CHARTS.attendanceDonut} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {PARENT_CHARTS.attendanceDonut.map((e) => (
                    <Cell key={e.name} fill={e.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Physical Fitness & BMI" subtitle="PE & Sports assessment">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={PARENT_CHARTS.fitnessProgress}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="metric" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="score" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* UPI Payment & Multilingual Voice Notice Player */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card flex flex-col justify-between">
            <div>
              <h2 className="font-display font-bold text-lg text-[#071F38]">Pay Pending Fee via UPI</h2>
              <p className="text-xs text-slate-500 mt-1">
                Instant digitally signed receipt delivered on payment.
              </p>
              <div className="mt-4 p-4 rounded-xl bg-[#F0F6FC] border border-blue-100 flex items-center justify-between">
                <div>
                  <div className="text-xs font-semibold text-slate-600">Term 3 Tuition + Lab</div>
                  <div className="text-xl font-display font-bold text-[#071F38]">
                    {feePaid || selectedChild.pendingFee === 0 ? '₹0 (Paid)' : `₹${selectedChild.pendingFee.toLocaleString('en-IN')}`}
                  </div>
                </div>
                <button
                  disabled={feePaid || selectedChild.pendingFee === 0}
                  onClick={() => setFeePaid(true)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition ${
                    feePaid || selectedChild.pendingFee === 0
                      ? 'bg-emerald-600 text-white'
                      : 'bg-ocean-gradient text-white shadow-md hover:opacity-95'
                  }`}
                >
                  {feePaid || selectedChild.pendingFee === 0 ? '✓ Receipt Downloaded' : 'Pay Now (UPI)'}
                </button>
              </div>
            </div>
          </div>

          <div className="bg-navy-gradient text-white rounded-2xl p-6 shadow-xl">
            <span className="text-xs font-bold uppercase tracking-wider text-[#29D8FF]">
              Multilingual AI Text-to-Voice Notice
            </span>
            <h2 className="font-display font-bold text-lg mt-1">Annual Sports Meet &amp; PTM Circular</h2>
            <p className="text-xs text-sky-100/80 mt-1">
              Listen to school circulars synthesized naturally in your preferred language.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {[
                { code: 'EN', label: 'Play English' },
                { code: 'TA', label: 'Play தமிழ் (Tamil)' },
                { code: 'HI', label: 'Play हिन्दी (Hindi)' },
              ].map((lang) => (
                <button
                  key={lang.code}
                  onClick={() => setPlayingLang(playingLang === lang.code ? null : lang.code)}
                  className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold transition ${
                    playingLang === lang.code
                      ? 'bg-[#29D8FF] text-[#071F38]'
                      : 'bg-white/15 hover:bg-white/25 text-white'
                  }`}
                >
                  {playingLang === lang.code ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
                  {lang.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
