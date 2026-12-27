// Dynamic RBAC-aware workspace rendering role responsibilities, restrictions, and interactive views for all 25 modules.
import { useState } from 'react';
import { useParams } from 'react-router-dom';
import * as Icons from 'lucide-react';
import { CheckCircle2, Sparkles, Volume2, ShieldAlert, Info } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import DataTable from '../../components/common/DataTable.jsx';
import PermissionBadge from '../../components/common/PermissionBadge.jsx';
import { MODULES, MODULE_TIERS } from '../../config/modules.js';
import { getPermission, getRawPermission, ROLES } from '../../config/rbacConfig.js';
import { useAuth } from '../../context/AuthContext.jsx';
import { MODULE_CONTENT } from './moduleConfigs.js';

export default function ModuleWorkspace({ moduleKey: propKey }) {
  const { moduleKey: paramKey } = useParams();
  const activeKey = propKey || paramKey;
  const { user, toggleModule } = useAuth();
  const [actionToast, setActionToast] = useState('');

  const modMeta = MODULES.find((m) => m.key === activeKey) || MODULES[0];
  const tierMeta = MODULE_TIERS.find((t) => t.id === modMeta.tier);
  const roleMeta = ROLES.find((r) => r.key === user?.role);
  const perm = getPermission(user?.role, modMeta.key);
  const rawPerm = getRawPermission(user?.role, modMeta.key);
  const content = MODULE_CONTENT[modMeta.key] || { actionLabel: 'Update', columns: [], rows: [] };
  const IconComp = Icons[modMeta.icon] || Icons.Box;

  const canWrite = ['F', 'W', 'A'].includes(perm);

  const handleAction = () => {
    setActionToast(`${content.actionLabel} executed under ${rawPerm} permission for ${user?.role}.`);
    setTimeout(() => setActionToast(''), 4000);
  };

  return (
    <DashboardLayout>
      <div className="space-y-5">
        {/* Module Header */}
        <div className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-2xl bg-ocean-gradient text-white flex items-center justify-center shadow-md shrink-0">
              <IconComp className="w-6 h-6" />
            </div>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="font-display font-bold text-xl sm:text-2xl text-[#071F38]">
                  {modMeta.name}
                </h1>
                <PermissionBadge code={perm} rawCode={rawPerm} />
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {tierMeta?.name} · {modMeta.summary}
              </p>
            </div>
          </div>

          {canWrite ? (
            <button
              onClick={handleAction}
              className="shrink-0 inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-ocean-gradient text-white text-xs font-semibold shadow-md hover:opacity-95 transition"
            >
              <Sparkles className="w-4 h-4" />
              {perm === 'A' ? `Approve / ${content.actionLabel}` : content.actionLabel}
            </button>
          ) : (
            <span className="shrink-0 inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-100 text-slate-600 text-xs font-semibold">
              <ShieldAlert className="w-4 h-4" /> Read-Only Access ({rawPerm})
            </span>
          )}
        </div>

        {/* Role Scope & Restriction Notice */}
        {roleMeta && (
          <div className="bg-[#F0F6FC] rounded-2xl border border-blue-100 px-5 py-3.5 flex flex-col md:flex-row md:items-center justify-between gap-2 text-xs">
            <div className="flex items-start gap-2 text-[#071F38]">
              <Info className="w-4 h-4 text-sky-600 shrink-0 mt-0.5" />
              <span>
                <strong>{roleMeta.label} ({roleMeta.primaryInterface}):</strong> {roleMeta.restrictions}
              </span>
            </div>
          </div>
        )}

        {actionToast && (
          <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{actionToast}</span>
          </div>
        )}

        {/* Special interactive panel for Tenant Settings (Admin F only) */}
        {modMeta.key === 'tenant_settings' && perm === 'F' && (
          <div className="bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card">
            <h2 className="font-display font-bold text-sm text-[#071F38] mb-3">
              Individual Module Feature-Flag Toggles (Live Sidebar Sync)
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
              {MODULES.filter((m) => m.tier !== 'core').map((m) => {
                const enabled = user?.activeModules?.includes(m.key);
                return (
                  <button
                    key={m.key}
                    onClick={() => toggleModule(m.key)}
                    className={`p-3 rounded-xl border text-left text-xs font-semibold flex items-center justify-between transition ${
                      enabled
                        ? 'bg-[#F0F6FC] border-sky-300 text-[#071F38]'
                        : 'bg-slate-50 border-slate-200 text-slate-400'
                    }`}
                  >
                    <span className="truncate">{m.name}</span>
                    <span className={`px-2 py-0.5 rounded-full text-[10px] ${enabled ? 'bg-sky-600 text-white' : 'bg-slate-200 text-slate-600'}`}>
                      {enabled ? 'ON' : 'OFF'}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Special interactive banner for Multilingual TTS */}
        {modMeta.key === 'tts_translation' && (
          <div className="bg-navy-gradient text-white rounded-2xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <Volume2 className="w-6 h-6 text-[#29D8FF] shrink-0" />
              <div>
                <div className="font-display font-bold text-sm">Natural Voice Synthesis Ready</div>
                <div className="text-xs text-sky-100/80">Supports English, Hindi, Tamil, Telugu &amp; Marathi dialects</div>
              </div>
            </div>
            <button
              onClick={handleAction}
              className="px-4 py-2 rounded-xl bg-[#29D8FF] text-[#071F38] text-xs font-bold"
            >
              Preview Audio Notice
            </button>
          </div>
        )}

        {/* Module DataTable */}
        <DataTable
          columns={content.columns}
          data={content.rows}
          searchPlaceholder={`Search ${modMeta.name.toLowerCase()}...`}
        />
      </div>
    </DashboardLayout>
  );
}
