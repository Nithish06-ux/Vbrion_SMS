import { Button } from '../../components/ui/button';
// Real FastAPI JWT + Cookie login page with school selection, password toggle, forgot-password flow, and dev-only role cards.
import { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  GraduationCap,
  Lock,
  Mail,
  Building2,
  Eye,
  EyeOff,
  ArrowLeft,
  ShieldCheck,
  Sparkles,
  Loader2,
  AlertCircle,
  CheckCircle2,
  X,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext.jsx';
import axiosClient from '../../api/axiosClient.js';

export default function Login() {
  const [schools, setSchools] = useState([]);
  const [schoolCode, setSchoolCode] = useState('greenfield');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [demoCards, setDemoCards] = useState([]);

  // Forgot / Reset Password modal state
  const [forgotOpen, setForgotOpen] = useState(false);
  const [forgotEmail, setForgotEmail] = useState('');
  const [forgotSchool, setForgotSchool] = useState('greenfield');
  const [resetToken, setResetToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [forgotStep, setForgotStep] = useState('request'); // 'request' | 'reset' | 'done'
  const [forgotMsg, setForgotMsg] = useState('');
  const [forgotError, setForgotError] = useState('');
  const [forgotLoading, setForgotLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    axiosClient
      .get('/auth/schools')
      .then(({ data }) => {
        setSchools(data || []);
        if (data?.length && !data.some((s) => s.school_code === schoolCode)) {
          const gf = data.find((s) => s.school_code === 'greenfield');
          if (gf) setSchoolCode(gf.school_code);
        }
      })
      .catch(() => {});

    // Demo quick-fill cards are strictly hidden in production builds
    if (process.env.NODE_ENV === 'development') {
      axiosClient
        .get('/auth/demo-accounts')
        .then(({ data }) => setDemoCards(data?.accounts || []))
        .catch(() => setDemoCards([]));
    }
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Please enter both your email address and password.');
      return;
    }
    setLoading(true);
    try {
      const authenticated = await login({
        school_code: schoolCode.trim() || 'platform',
        email: email.trim(),
        password,
      });
      navigate(authenticated.dashboardPath || '/admin/dashboard', { replace: true });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          'Unable to sign in. Check your school code, email, and password.'
      );
    } finally {
      setLoading(false);
    }
  };

  const applyDemoCard = (card) => {
    setSchoolCode(card.school_code);
    setEmail(card.email);
    setPassword('');
    setError('');
  };

  const handleForgotSubmit = async (e) => {
    e.preventDefault();
    setForgotError('');
    setForgotMsg('');
    setForgotLoading(true);
    try {
      if (forgotStep === 'request') {
        const { data } = await axiosClient.post('/auth/forgot-password', {
          school_code: forgotSchool,
          email: forgotEmail,
        });
        setForgotMsg(data.message);
        if (data.reset_token_preview) {
          setResetToken(data.reset_token_preview);
        }
        setForgotStep('reset');
      } else {
        const { data } = await axiosClient.post('/auth/reset-password', {
          token: resetToken,
          new_password: newPassword,
        });
        setForgotMsg(data.message);
        setForgotStep('done');
      }
    } catch (err) {
      setForgotError(err.response?.data?.detail || 'Request failed. Please try again.');
    } finally {
      setForgotLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-2 bg-[#F0F6FC]">
      {/* Left Brand Panel */}
      <div className="bg-navy-gradient text-white p-8 lg:p-14 flex flex-col justify-between relative overflow-hidden">
        <div className="absolute -bottom-24 -right-24 w-80 h-80 rounded-full bg-[#29D8FF]/15 blur-3xl pointer-events-none" />
        <div>
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-xs font-semibold text-sky-200 hover:text-white mb-10"
          >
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
            Secure Access for Every Campus Role.
          </h2>
          <p className="mt-4 text-sm text-sky-100/80 max-w-md leading-relaxed">
            Authenticated via FastAPI JWT access tokens, rotating HttpOnly refresh cookies,
            Argon2id password hashing, CSRF protection, and PostgreSQL Row-Level Security.
          </p>
        </div>

        <div className="mt-10 space-y-3 text-xs text-sky-100/85">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="w-4 h-4 text-[#29D8FF]" /> Strict tenant-scoped RBAC &amp; Row-Level Security
          </div>
          <div className="flex items-center gap-2.5">
            <Sparkles className="w-4 h-4 text-[#29D8FF]" /> Supports State, CBSE, ICSE, IB &amp; Cambridge boards
          </div>
        </div>
      </div>

      {/* Right Login Card */}
      <div className="p-6 sm:p-10 lg:p-12 flex items-center justify-center">
        <div className="w-full max-w-md bg-white rounded-2xl border border-blue-100 p-7 shadow-blue-card">
          <h3 className="font-display font-bold text-2xl text-[#071F38]">Sign in to Portal</h3>
          <p className="text-xs text-slate-500 mt-1">
            Select your school (or <span className="font-semibold">platform</span> for Super Admin)
          </p>

          {error && (
            <div className="mt-4 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-start gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-5 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                School Code
              </label>
              <div className="relative">
                <Building2 className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  list="school-options"
                  value={schoolCode}
                  onChange={(e) => setSchoolCode(e.target.value)}
                  placeholder="greenfield"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
                />
                <datalist id="school-options">
                  <option value="platform">Platform Super Admin</option>
                  {schools.map((s) => (
                    <option key={s.school_code} value={s.school_code}>
                      {s.display_name} ({s.education_board})
                    </option>
                  ))}
                </datalist>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Email Address
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="admin@school.test"
                  className="w-full pl-9 pr-3 py-2.5 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-semibold text-slate-700">Password</label>
                <button
                  type="button"
                  onClick={() => {
                    setForgotSchool(schoolCode === 'platform' ? 'greenfield' : schoolCode);
                    setForgotEmail(email);
                    setForgotStep('request');
                    setForgotMsg('');
                    setForgotError('');
                    setForgotOpen(true);
                  }}
                  className="text-[11px] font-semibold text-sky-600 hover:underline"
                >
                  Forgot password?
                </button>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
                  className="w-full pl-9 pr-10 py-2.5 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-400"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <Button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm shadow-lg shadow-sky-500/25 hover:opacity-95 transition flex items-center justify-center gap-2 disabled:opacity-60"
            >
              {loading && <Loader2 className="w-4 h-4 animate-spin" />}
              {loading ? 'Signing in…' : 'Sign In'}
            </Button>
          </form>

          {/* Development-only Quick-Fill Role Cards (no passwords embedded; hidden in production) */}
          {process.env.NODE_ENV === 'development' && demoCards.length > 0 && (
            <div className="mt-6 pt-5 border-t border-slate-100">
              <div className="flex items-center justify-between mb-2.5">
                <span className="text-[11px] font-bold uppercase tracking-wider text-[#1B365D]">
                  Dev Quick-Fill Accounts
                </span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
                  Local Dev Only
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2">
                {demoCards.map((card) => (
                  <button
                    key={card.role}
                    type="button"
                    onClick={() => applyDemoCard(card)}
                    className="px-2.5 py-2 rounded-xl border border-blue-100 bg-[#F0F6FC] hover:bg-ocean-gradient hover:text-white hover:border-transparent text-left transition-all group"
                  >
                    <div className="text-[11px] font-bold text-[#071F38] group-hover:text-white truncate">
                      {card.label}
                    </div>
                    <div className="text-[10px] text-slate-500 group-hover:text-sky-100 truncate">
                      {card.name}
                    </div>
                  </button>
                ))}
              </div>
              <p className="text-[10px] text-slate-400 mt-2">
                Click a role card to prefill its school code &amp; email, then enter the password from your local <code className="font-mono">backend/.env.demo</code>.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Forgot / Reset Password Modal */}
      {forgotOpen && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-md p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h4 className="font-display font-bold text-lg text-[#071F38]">
                {forgotStep === 'request'
                  ? 'Reset Your Password'
                  : forgotStep === 'reset'
                    ? 'Enter Reset Token'
                    : 'Password Updated'}
              </h4>
              <button
                onClick={() => setForgotOpen(false)}
                className="text-slate-400 hover:text-slate-700"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {forgotError && (
              <div className="mb-3 p-2.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">
                {forgotError}
              </div>
            )}
            {forgotMsg && (
              <div className="mb-3 p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs flex items-start gap-2">
                <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{forgotMsg}</span>
              </div>
            )}

            {forgotStep !== 'done' ? (
              <form onSubmit={handleForgotSubmit} className="space-y-3">
                {forgotStep === 'request' ? (
                  <>
                    <input
                      type="text"
                      value={forgotSchool}
                      onChange={(e) => setForgotSchool(e.target.value)}
                      placeholder="School code (e.g. greenfield)"
                      required
                      className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
                    />
                    <input
                      type="email"
                      value={forgotEmail}
                      onChange={(e) => setForgotEmail(e.target.value)}
                      placeholder="Your account email"
                      required
                      className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
                    />
                  </>
                ) : (
                  <>
                    <input
                      type="text"
                      value={resetToken}
                      onChange={(e) => setResetToken(e.target.value)}
                      placeholder="Reset token"
                      required
                      className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl font-mono"
                    />
                    <input
                      type="password"
                      value={newPassword}
                      onChange={(e) => setNewPassword(e.target.value)}
                      placeholder="New password (min 8 characters)"
                      minLength={8}
                      required
                      className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
                    />
                  </>
                )}
                <Button
                  type="submit"
                  disabled={forgotLoading}
                  className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm disabled:opacity-60"
                >
                  {forgotLoading
                    ? 'Submitting…'
                    : forgotStep === 'request'
                      ? 'Request Reset Token'
                      : 'Reset Password'}
                </Button>
              </form>
            ) : (
              <button
                onClick={() => setForgotOpen(false)}
                className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm"
              >
                Back to Sign In
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
