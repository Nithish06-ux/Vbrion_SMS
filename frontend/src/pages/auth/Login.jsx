// Split-screen login page with email/phone form and 7-role Quick Demo Role Switcher.
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { GraduationCap, Lock, Mail, Sparkles, ArrowLeft, ShieldCheck } from 'lucide-react';
import { useAuth } from '../../context/AuthContext.jsx';
import { ROLES } from '../../config/rbacConfig.js';

export default function Login() {
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const { loginWithRole, loginWithCredentials } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();
    const user = loginWithCredentials(identifier);
    const meta = ROLES.find((r) => r.key === user.role);
    navigate(meta?.dashboardPath || '/dashboard/admin');
  };

  const handleQuickRole = (roleObj) => {
    loginWithRole(roleObj.key);
    navigate(roleObj.dashboardPath);
  };

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-2 bg-[#F0F6FC]">
      {/* Left Brand Panel */}
      <div className="bg-navy-gradient text-white p-8 lg:p-14 flex flex-col justify-between relative overflow-hidden">
        <div className="absolute -bottom-24 -right-24 w-80 h-80 rounded-full bg-[#29D8FF]/15 blur-3xl pointer-events-none" />
        <div>
          <Link to="/" className="inline-flex items-center gap-2 text-xs font-semibold text-sky-200 hover:text-white mb-10">
            <ArrowLeft className="w-4 h-4" /> Back to Landing Page
          </Link>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-11 h-11 rounded-xl bg-ocean-gradient flex items-center justify-center shadow-lg">
              <GraduationCap className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="font-display font-bold text-2xl">
                EduPulse <span className="text-[#29D8FF]">K-12</span>
              </h1>
              <p className="text-xs text-sky-200/80">Multi-Tenant School Operating System</p>
            </div>
          </div>

          <h2 className="font-display font-bold text-3xl lg:text-4xl leading-tight mt-6">
            One Unified Portal for Every Stakeholder.
          </h2>
          <p className="mt-4 text-sm text-sky-100/80 max-w-md leading-relaxed">
            Test our strict 7-role RBAC enforcement, live Tier 2/3/4 module toggles, and interactive
            analytics dashboards instantly using the Quick Demo Role Switcher.
          </p>
        </div>

        <div className="mt-10 space-y-3 text-xs text-sky-100/85">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="w-4 h-4 text-[#29D8FF]" /> Tenant-scoped JWT + Role-Based Access Control
          </div>
          <div className="flex items-center gap-2.5">
            <Sparkles className="w-4 h-4 text-[#29D8FF]" /> 25 Modular Packs across 4 R&amp;D Packaging Tiers
          </div>
        </div>
      </div>

      {/* Right Login & Quick Demo Switcher */}
      <div className="p-6 sm:p-10 lg:p-14 flex items-center justify-center">
        <div className="w-full max-w-md bg-white rounded-2xl border border-blue-100 p-7 shadow-blue-card">
          <h3 className="font-display font-bold text-2xl text-[#071F38]">Sign in to Portal</h3>
          <p className="text-xs text-slate-500 mt-1">
            National Public Academy, Bengaluru (CBSE + IB Continuum)
          </p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Email or Phone Number
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="admin@npa-blr.edu.in"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Password</label>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
                />
              </div>
            </div>

            <button
              type="submit"
              className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm shadow-lg shadow-sky-500/25 hover:opacity-95 transition"
            >
              Sign In
            </button>
          </form>

          {/* 7-Role Quick Demo Switcher */}
          <div className="mt-7 pt-6 border-t border-slate-100">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold uppercase tracking-wider text-[#1B365D]">
                Quick Demo Role Switcher
              </span>
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-sky-50 text-sky-700 border border-sky-200">
                Instant Mock JWT
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2">
              {ROLES.map((roleObj) => (
                <button
                  key={roleObj.key}
                  type="button"
                  onClick={() => handleQuickRole(roleObj)}
                  className="px-3 py-2 rounded-xl border border-blue-100 bg-[#F0F6FC] hover:bg-ocean-gradient hover:text-white hover:border-transparent text-left transition-all group"
                >
                  <div className="text-xs font-bold text-[#071F38] group-hover:text-white">
                    {roleObj.shortLabel}
                  </div>
                  <div className="text-[10px] text-slate-500 group-hover:text-sky-100 truncate">
                    {roleObj.key}
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
