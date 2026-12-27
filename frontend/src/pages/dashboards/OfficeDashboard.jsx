// Office / Accountant Dashboard: Finance & Front-Desk Operations with 4 KPIs, 3 Recharts charts & quick actions.
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { IndianRupee, UserPlus, FileText, Package, BellRing, Receipt } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import ChartCard from '../../components/common/ChartCard.jsx';
import { OFFICE_CHARTS } from '../../data/mockData.js';

export default function OfficeDashboard() {
  const navigate = useNavigate();
  const [reminderSent, setReminderSent] = useState(false);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">Finance &amp; Front-Desk Operations</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              UPI/Cash Reconciliation, Admissions CRM, TC Generation &amp; Campus Inventory
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => navigate('/modules/fees')}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-md"
            >
              <Receipt className="w-4 h-4" /> Quick Fee Receipt
            </button>
            <button
              onClick={() => setReminderSent(true)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white border border-blue-200 text-[#1B365D] text-xs font-semibold hover:bg-blue-50"
            >
              <BellRing className="w-4 h-4 text-sky-600" /> Send Defaulter Reminders
            </button>
          </div>
        </div>

        {reminderSent && (
          <div className="p-3.5 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-xs font-semibold flex justify-between">
            <span>WhatsApp &amp; UPI Payment Links dispatched to 115 overdue fee accounts.</span>
            <button onClick={() => setReminderSent(false)} className="underline">Close</button>
          </div>
        )}

        {/* 4 KPIs */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Today's Collection" value="₹6.90 L" subtitle="88% via UPI / QR · 12% Cash" trend="+14.2%" icon={IndianRupee} variant="blue" />
          <StatCard title="Active Enquiries" value="420" subtitle="178 enrolled for 2027–28" trend="+18%" icon={UserPlus} variant="navy" />
          <StatCard title="TC / Bonafide Queue" value="7" subtitle="Ready for Principal e-sign" icon={FileText} variant="cyan" />
          <StatCard title="Low-Stock Alerts" value="4 Items" subtitle="Lab reagents & cricket kits" icon={Package} variant="indigo" />
        </div>

        {/* 3 Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Daily UPI vs. Cash Collection (₹ L)" subtitle="Current week reconciliation">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={OFFICE_CHARTS.dailyCollection}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="upi" stackId="a" name="UPI / QR" fill="#0EA5E9" />
                <Bar dataKey="cash" stackId="a" name="Cashier Desk" fill="#1B365D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Fee Status Overview" subtitle="1,840 student ledgers">
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={OFFICE_CHARTS.feeStatus} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {OFFICE_CHARTS.feeStatus.map((e) => (
                    <Cell key={e.name} fill={e.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Admissions Funnel Conversion" subtitle="2027–28 Intake Cycle">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={OFFICE_CHARTS.admissionsFunnel}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="stage" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Low Stock Alert Cards */}
        <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
          <h2 className="font-display font-bold text-lg text-[#071F38] mb-3">Low-Stock Inventory Alerts</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {[
              { item: 'A4 Exam Answer Sheets', qty: '14 Reams left', min: 'Min: 50' },
              { item: 'Chemistry Lab Titration Kits', qty: '6 Sets left', min: 'Min: 20' },
              { item: 'Cricket Leather Balls (U-16)', qty: '8 Units left', min: 'Min: 25' },
              { item: 'First-Aid Infirmary Packs', qty: '5 Boxes left', min: 'Min: 15' },
            ].map((s) => (
              <div key={s.item} className="p-3.5 rounded-xl bg-[#F0F6FC] border border-blue-100">
                <div className="text-xs font-bold text-[#071F38]">{s.item}</div>
                <div className="text-xs text-rose-600 font-semibold mt-1">{s.qty}</div>
                <div className="text-[11px] text-slate-500">{s.min}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
