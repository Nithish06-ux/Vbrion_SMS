import SchoolEditor from '../admin/SchoolEditor';
// Platform Super Admin dashboard listing all schools separately from tenant school portals.
import { useEffect, useState } from 'react';
import { Building2, ShieldCheck, CheckCircle2, Globe } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import axiosClient from '../../api/axiosClient.js';

export default function SuperAdminDashboard() {
  const [data, setData] = useState({ total_schools: 0, active_schools: 0, platform_admins: 0, schools: [] });
  const [error, setError] = useState('');

  const [editing, setEditing] = useState(null);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    axiosClient
      .get('/platform/schools')
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.detail || 'Failed to load platform schools.'));
  }, [revision]);

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="font-display font-bold text-2xl text-[#071F38]">Platform Super Admin Console</h1>
          <p className="text-sm text-slate-500">
            Manage multi-tenant schools, subscriptions, and platform administrators (isolated from school user accounts).
          </p>
        </div>

        <button onClick={() => setEditing({})} className="rounded-lg bg-navy-900 px-4 py-2 text-sm text-white">Add school</button>
        {editing && <SchoolEditor school={editing} modules={data.modules || []} close={saved => {
          setEditing(null);
          if (saved) setRevision(n => n + 1);
        }} />}
        {error && (
          <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <StatCard title="Total Schools" value={data.total_schools} icon={Building2} trend="Multi-tenant" />
          <StatCard title="Active Schools" value={data.active_schools} icon={CheckCircle2} trend="Operational" />
          <StatCard title="Platform Admins" value={data.platform_admins} icon={ShieldCheck} trend="Separate identity" />
        </div>

        <div className="bg-white rounded-2xl border border-blue-100 shadow-blue-card overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-100 flex items-center gap-2">
            <Globe className="w-4 h-4 text-sky-600" />
            <h2 className="font-display font-bold text-base text-[#071F38]">Registered Tenant Schools</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-[#F0F6FC] text-slate-600 text-xs uppercase">
                <tr>
                  <th className="px-6 py-3 text-left">School Name</th>
                  <th className="px-6 py-3 text-left">Code</th>
                  <th className="px-6 py-3 text-left">Board</th>
                  <th className="px-6 py-3 text-left">Location</th>
                  <th className="px-6 py-3 text-left">Plan</th>
                  <th className="px-6 py-3 text-left">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.schools.map((s) => (
                  <tr key={s.id} className="hover:bg-sky-50/40">
                    <td className="px-6 py-3.5 font-semibold text-[#071F38]"><button className="text-sky-700 underline" onClick={() => setEditing(s)}>{s.display_name}</button>
                      <div className="text-xs font-normal">{s.active_users} active users</div></td>
                    <td className="px-6 py-3.5 font-mono text-xs text-slate-600">{s.school_code}</td>
                    <td className="px-6 py-3.5">{s.education_board}</td>
                    <td className="px-6 py-3.5 text-slate-600">
                      {[s.city, s.state].filter(Boolean).join(', ') || '—'}
                    </td>
                    <td className="px-6 py-3.5 capitalize">{s.subscription_plan}</td>
                    <td className="px-6 py-3.5">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                          s.status === 'active'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : 'bg-rose-50 text-rose-700 border border-rose-200'
                        }`}
                      >
                        {s.status}
                      </span>
                    </td>
                  </tr>
                ))}
                {data.schools.length === 0 && (
                  <tr>
                    <td colSpan={6} className="px-6 py-8 text-center text-slate-400">
                      No schools found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
