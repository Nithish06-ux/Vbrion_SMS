// Collapsible midnight-navy gradient sidebar rendering only activeModules permitted for the current role.
import { NavLink } from 'react-router-dom';
import * as Icons from 'lucide-react';
import { useAuth } from '../../context/AuthContext.jsx';
import { MODULES, MODULE_TIERS } from '../../config/modules.js';
import { canAccessModule, getPermission, ROLES } from '../../config/rbacConfig.js';
import { ChevronLeft, ChevronRight, LayoutDashboard, GraduationCap, X } from 'lucide-react';

export default function Sidebar({ collapsed, setCollapsed, mobileOpen, setMobileOpen }) {
  const { user } = useAuth();
  if (!user) return null;

  const roleMeta = ROLES.find((r) => r.key === user.role) || ROLES[0];

  const visibleModules = MODULES.filter(
    (mod) => user.activeModules?.includes(mod.key) && canAccessModule(user.role, mod.key)
  );

  const navContent = (
    <div className="h-full flex flex-col bg-navy-gradient text-white select-none">
      {/* Brand Header */}
      <div className="h-16 px-4 flex items-center justify-between border-b border-white/10 shrink-0">
        <div className="flex items-center gap-2.5 overflow-hidden">
          <div className="w-9 h-9 rounded-xl bg-ocean-gradient flex items-center justify-center shadow-lg shrink-0">
            <GraduationCap className="w-5 h-5 text-white" />
          </div>
          {!collapsed && (
            <div className="truncate">
              <div className="font-display font-bold text-base tracking-tight leading-none">
                EduPulse <span className="text-[#29D8FF]">K-12</span>
              </div>
              <div className="text-[10px] text-sky-200/80 mt-0.5 truncate">{user.tenantName}</div>
            </div>
          )}
        </div>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="hidden lg:flex w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 items-center justify-center text-sky-200 transition-colors"
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
        <button
          onClick={() => setMobileOpen(false)}
          className="lg:hidden w-7 h-7 rounded-lg bg-white/10 flex items-center justify-center text-sky-200"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Navigation Links */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        <div className="space-y-1">
          <NavLink
            to={roleMeta.dashboardPath}
            onClick={() => setMobileOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-semibold transition-all ${
                isActive
                  ? 'bg-ocean-gradient text-white shadow-lg shadow-sky-500/25'
                  : 'text-sky-100/80 hover:bg-white/10 hover:text-white'
              }`
            }
          >
            <LayoutDashboard className="w-4 h-4 shrink-0" />
            {!collapsed && <span>{roleMeta.shortLabel} Dashboard</span>}
          </NavLink>
          {user.role === 'ADMIN' && (
            <NavLink
              to="/admin/users"
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-semibold transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-[#0EA5E9] to-[#2563EB] text-white shadow-md shadow-sky-500/20'
                    : 'text-sky-100/80 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icons.Users className="w-4 h-4 shrink-0" />
              {!collapsed && <span>User Management</span>}
            </NavLink>
          )}
        </div>

        {MODULE_TIERS.map((tier) => {
          const tierMods = visibleModules.filter((m) => m.tier === tier.id);
          if (tierMods.length === 0) return null;

          return (
            <div key={tier.id}>
              {!collapsed && (
                <div className="px-3 mb-1.5 flex items-center justify-between">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-sky-300/70">
                    {tier.name.split('—')[1]?.trim() || tier.name}
                  </span>
                  <span className="text-[9px] px-1.5 py-0.5 rounded bg-white/10 text-[#29D8FF]">
                    {tierMods.length}
                  </span>
                </div>
              )}
              <div className="space-y-1">
                {tierMods.map((mod) => {
                  const IconComp = Icons[mod.icon] || Icons.Box;
                  const permCode = getPermission(user.role, mod.key);
                  return (
                    <NavLink
                      key={mod.key}
                      to={mod.route}
                      onClick={() => setMobileOpen(false)}
                      title={collapsed ? `${mod.name} (${permCode})` : undefined}
                      className={({ isActive }) =>
                        `flex items-center justify-between gap-2 px-3 py-2 rounded-xl text-xs font-medium transition-all ${
                          isActive
                            ? 'bg-gradient-to-r from-[#0EA5E9] to-[#2563EB] text-white shadow-md shadow-sky-500/20'
                            : 'text-sky-100/75 hover:bg-white/10 hover:text-white'
                        }`
                      }
                    >
                      <span className="flex items-center gap-3 truncate">
                        <IconComp className="w-4 h-4 shrink-0" />
                        {!collapsed && <span className="truncate">{mod.name}</span>}
                      </span>
                      {!collapsed && (
                        <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-white/10 text-[#29D8FF] shrink-0">
                          {permCode}
                        </span>
                      )}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside
        className={`hidden lg:block shrink-0 transition-all duration-300 ${
          collapsed ? 'w-20' : 'w-68 w-[272px]'
        }`}
      >
        <div className="sticky top-0 h-screen">{navContent}</div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-[#071F38]/60 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <div className="relative w-72 max-w-[85vw] h-full z-10">{navContent}</div>
        </div>
      )}
    </>
  );
}
