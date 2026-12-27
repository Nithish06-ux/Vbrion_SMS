// Admin Dashboard: System & IT Control Center with 4 KPIs, 3 Recharts charts, and live Tier 2/3/4 toggles.
import { useNavigate } from 'react-router-dom';
import { Users, Cpu, Layers, ShieldCheck, ArrowUpRight, Power } from 'lucide-react';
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
import { useAuth } from '../../context/AuthContext.jsx';
import { ADMIN_CHARTS } from '../../data/mockData.js';
import { MODULES, MODULE_TIERS } from '../../config/modules.js';

export default function AdminDashboard() {
  const { user, toggleTier } = useAuth();
  const navigate = useNavigate();

  const isTierEnabled = (tierId) => {
    const tierMods = MODULES.filter((m) => m.tier === tierId).map((m) => m.key);
    return tierMods.some((k) => user?.activeModules?.includes(k));
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">
              System &amp; IT Control Center
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Tenant: {user?.tenantName} · Live Feature-Flag &amp; Hardware Sync Monitoring
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => navigate('/modules/audit_logs')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-white border border-blue-200 text-[#1B365D] text-xs font-semibold hover:bg-blue-50"
            >
              Audit Logs <ArrowUpRight className="w-4 h-4" />
            </button>
            <button
              onClick={() => navigate('/modules/tenant_settings')}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-md hover:opacity-95"
            >
              Tenant &amp; Board Config <ArrowUpRight className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* 4 KPI Stat Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatCard title="Active Tenant Users" value="3,614" subtitle="Across all 7 RBAC roles" trend="+4.2%" icon={Users} variant="blue" />
          <StatCard title="Enabled Modules" value={`${user?.activeModules?.length || 0} / 25`} subtitle="4-Tier SaaS Packaging" icon={Layers} variant="navy" />
          <StatCard title="Biometric & GPS Devices" value="42 / 44" subtitle="2 bus trackers on offline queue" trend="95.4% online" icon={Cpu} variant="cyan" />
          <StatCard title="API & Sync Uptime" value="99.8%" subtitle="IndexedDB offline queue healthy" trend="+0.3%" icon={ShieldCheck} variant="indigo" />
        </div>

        {/* 3 Recharts Visualizations */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <ChartCard title="Active Users by Role" subtitle="Live tenant user distribution">
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={ADMIN_CHARTS.usersByRole} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={3}>
                  {ADMIN_CHARTS.usersByRole.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="Module Tier Adoption (%)" subtitle="Weekly active usage across campus">
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={ADMIN_CHARTS.tierAdoption} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="tier" width={100} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="adoption" fill="#0EA5E9" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard title="API Sync & Offline Queue" subtitle="Sync success rate (%) vs queued items">
            <ResponsiveContainer width="100%" height={240}>
              <AreaChart data={ADMIN_CHARTS.syncHealth}>
                <defs>
                  <linearGradient id="syncGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0EA5E9" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#0EA5E9" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                <YAxis domain={[95, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="synced" stroke="#2563EB" fill="url(#syncGrad)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Live Module Tier Toggles */}
        <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-display font-bold text-lg text-[#071F38]">
                Live Tier 2 / 3 / 4 Module Pack Switches
              </h2>
              <p className="text-xs text-slate-500">
                Toggle packs below to dynamically show or hide modules in the Sidebar in real time.
              </p>
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
            {MODULE_TIERS.map((tier) => {
              const enabled = isTierEnabled(tier.id);
              return (
                <div key={tier.id} className="p-4 rounded-xl border border-blue-100 bg-[#F0F6FC] flex flex-col justify-between gap-3">
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-[#071F38]">{tier.name}</span>
                      {tier.alwaysOn && (
                        <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-blue-100 text-blue-700">
                          Locked On
                        </span>
                      )}
                    </div>
                    <p className="text-[11px] text-slate-600 mt-1">{tier.description}</p>
                  </div>
                  <button
                    disabled={tier.alwaysOn}
                    onClick={() => toggleTier(tier.id, !enabled)}
                    className={`inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold transition ${
                      tier.alwaysOn
                        ? 'bg-slate-200 text-slate-500 cursor-not-allowed'
                        : enabled
                        ? 'bg-ocean-gradient text-white shadow-sm'
                        : 'bg-white border border-blue-200 text-slate-700 hover:bg-blue-50'
                    }`}
                  >
                    <Power className="w-3.5 h-3.5" />
                    {tier.alwaysOn ? 'Always Active' : enabled ? 'Pack Enabled (Click to Disable)' : 'Pack Disabled (Click to Enable)'}
                  </button>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
