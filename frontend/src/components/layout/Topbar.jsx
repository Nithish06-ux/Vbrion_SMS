// Top navigation bar with tenant badge, Parent multi-child switcher, offline status, and logout.
import { useNavigate } from 'react-router-dom';
import { Menu, LogOut, Bell, Wifi, Users, Shield } from 'lucide-react';
import { useAuth } from '../../context/AuthContext.jsx';
import { ROLES } from '../../config/rbacConfig.js';

export default function Topbar({ onMenuClick }) {
  const { user, logout, childrenList, selectedChild, setSelectedChildId } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;

  const roleMeta = ROLES.find((r) => r.key === user.role);

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <header className="h-16 bg-white/90 backdrop-blur-md border-b border-blue-100 px-4 lg:px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="lg:hidden p-2 rounded-xl text-slate-600 hover:bg-blue-50"
          aria-label="Open menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="hidden sm:flex items-center gap-2">
          <span className="px-2.5 py-1 rounded-lg bg-[#F0F6FC] border border-blue-100 text-xs font-semibold text-[#1B365D]">
            {user.board}
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-200 text-[11px] font-semibold text-emerald-700">
            <Wifi className="w-3 h-3" /> Synced
          </span>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Multi-Child Switcher for Parent Role */}
        {user.role === 'PARENT' && selectedChild && (
          <div className="flex items-center gap-2 bg-[#F0F6FC] border border-blue-200 rounded-xl px-3 py-1.5">
            <Users className="w-4 h-4 text-sky-600 shrink-0" />
            <select
              value={selectedChild.id}
              onChange={(e) => setSelectedChildId(e.target.value)}
              className="bg-transparent text-xs font-semibold text-[#071F38] focus:outline-none cursor-pointer"
            >
              {childrenList.map((child) => (
                <option key={child.id} value={child.id}>
                  {child.name} ({child.grade})
                </option>
              ))}
            </select>
          </div>
        )}

        <button
          onClick={() => navigate('/modules/notices')}
          className="relative p-2 rounded-xl bg-[#F0F6FC] hover:bg-blue-100 text-[#1B365D] transition-colors"
          title="Notices & Circulars"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-sky-500" />
        </button>

        <div className="hidden md:flex items-center gap-2.5 pl-2 border-l border-blue-100">
          <div className="text-right">
            <div className="text-xs font-bold text-[#071F38]">{user.name}</div>
            <div className="text-[11px] font-medium text-sky-600 flex items-center justify-end gap-1">
              <Shield className="w-3 h-3" />
              {roleMeta?.label || user.role}
            </div>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-rose-50 hover:text-rose-600 text-slate-700 text-xs font-semibold transition-colors"
        >
          <LogOut className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Logout</span>
        </button>
      </div>
    </header>
  );
}
