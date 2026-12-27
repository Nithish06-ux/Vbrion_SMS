// Public SaaS landing page showcasing 4-tier packaging, 7-role previews, and 5 signature differentiators.
import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  GraduationCap,
  ArrowRight,
  Layers,
  ShieldCheck,
  Trophy,
  Languages,
  Mic,
  AlertTriangle,
  Flame,
  CheckCircle2,
  Sparkles,
} from 'lucide-react';
import { MODULES, MODULE_TIERS } from '../config/modules.js';

const ROLE_PREVIEWS = [
  {
    key: 'ADMIN',
    label: 'Admin',
    title: 'System & IT Control Center',
    desc: 'Configure CBSE/ICSE/IB boards, toggle Tier 2–4 packs live, monitor hardware/GPS sync health, and audit user roles.',
    bullets: ['Live Tier 2/3/4 feature-flag toggles', 'Hardware, biometric & bus GPS status', 'Tenant-isolated RBAC & audit logs'],
  },
  {
    key: 'PRINCIPAL',
    label: 'Principal',
    title: 'Executive Command Center',
    desc: 'Track school-wide attendance & academics, review AI early-warning risk alerts, and trigger instant school closures.',
    bullets: ['One-click Emergency School Closure', 'Report card & TC final sign-off queue', 'At-risk student grade breakdown'],
  },
  {
    key: 'HR',
    label: 'HR',
    title: 'Staff & Payroll Hub',
    desc: 'Manage faculty onboarding, biometric staff attendance, one-click leave approvals, and monthly payroll prep.',
    bullets: ['Biometric attendance & shift sync', 'Department leave approval queue', 'Automated pay slip & deduction trends'],
  },
  {
    key: 'OFFICE_ACCOUNTANT',
    label: 'Office / Acct',
    title: 'Finance & Front-Desk Operations',
    desc: 'Run admission enquiry CRMs, reconcile UPI & cash fee collections, issue instant receipts, and manage inventory.',
    bullets: ['UPI vs. cash daily collection charts', 'Defaulter reminders & TC clearance', 'Admissions funnel & low-stock alerts'],
  },
  {
    key: 'TEACHER',
    label: 'Teacher',
    title: 'Classroom & Care Workspace',
    desc: 'Mark offline-ready attendance, enter marks, generate AI question papers, and use the protected Parent Voice/Chat.',
    bullets: ['Privacy-protected Advisor Voice/Chat', 'AI question paper & remark generator', 'Quick attendance & LMS lesson plans'],
  },
  {
    key: 'STUDENT',
    label: 'Student',
    title: 'Personal Learning & Growth Hub',
    desc: 'View timetables, submit LMS homework, track sports fitness metrics, enroll in summer coaching, and vote in elections.',
    bullets: ['Subject performance radar & portfolios', 'Coaching seat-counter enrollment', 'Student council election voting'],
  },
  {
    key: 'PARENT',
    label: 'Parent',
    title: 'Family Care & Safety Portal',
    desc: 'Switch between children, track bus GPS proximity, pay fees via UPI, play multilingual voice notices, and apply sick leave.',
    bullets: ['Multi-child switcher in topbar', 'Multilingual Text-to-Voice notices', 'One-touch sick leave & UPI pay'],
  },
];

const DIFFERENTIATORS = [
  {
    icon: Trophy,
    title: 'Sports & Extracurricular Metrics',
    desc: 'Longitudinal BMI, stamina, shuttle-run benchmarks, inter-house fixtures, and verified athletic achievement badges.',
  },
  {
    icon: Languages,
    title: 'Multilingual AI Text-to-Voice',
    desc: 'Instant translation and natural audio synthesis across English, Hindi, Tamil, Telugu, and Marathi for inclusive parent reach.',
  },
  {
    icon: Mic,
    title: 'Protected Advisor–Parent Voice/Chat',
    desc: 'Async voice notes & chats routed through the platform—zero personal phone exposure, auto-transcribed, with quiet hours.',
  },
  {
    icon: AlertTriangle,
    title: 'Automated Emergency Leave & Substitution',
    desc: 'One-touch student sick leave alerts infirmary & bus drivers; teacher leave auto-reassigns free-period substitutes.',
  },
  {
    icon: Flame,
    title: 'Summer Coaching & Student Leadership',
    desc: 'Self-service seasonal camp enrollment with live seat counters plus digital council elections and duty portfolios.',
  },
];

export default function LandingPage() {
  const [activeRole, setActiveRole] = useState(ROLE_PREVIEWS[0]);

  return (
    <div className="min-h-screen bg-[#F0F6FC] text-slate-800">
      {/* Top Navbar */}
      <nav className="bg-[#071F38]/95 backdrop-blur-md border-b border-white/10 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-ocean-gradient flex items-center justify-center text-white shadow-lg">
              <GraduationCap className="w-5 h-5" />
            </div>
            <span className="font-display font-bold text-lg text-white">
              EduPulse <span className="text-[#29D8FF]">K-12</span>
            </span>
          </div>
          <div className="flex items-center gap-3">
            <a
              href="#tiers"
              className="hidden sm:inline-block text-sm font-medium text-sky-100 hover:text-white px-3 py-2"
            >
              Explore Platform
            </a>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-ocean-gradient text-white text-sm font-semibold shadow-lg shadow-sky-500/25 hover:opacity-95 transition"
            >
              Login to Portal <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="bg-navy-gradient text-white relative overflow-hidden">
        <div className="absolute -top-24 -right-24 w-96 h-96 rounded-full bg-[#29D8FF]/10 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -left-24 w-96 h-96 rounded-full bg-[#0EA5E9]/15 blur-3xl pointer-events-none" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-20 lg:py-28 relative z-10 text-center">
          <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/10 border border-white/15 text-xs font-semibold text-[#29D8FF] mb-6">
            <Sparkles className="w-3.5 h-3.5" /> Multi-Tenant Modular SaaS · 25 Integrated Modules · 7 Roles
          </span>
          <h1 className="font-display font-extrabold text-3xl sm:text-5xl lg:text-6xl tracking-tight max-w-4xl mx-auto leading-tight">
            One Unified Platform for Every K–12 School:{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#29D8FF] to-[#38B6FF]">
              CBSE, ICSE, State, IB &amp; Cambridge
            </span>
          </h1>
          <p className="mt-6 text-base sm:text-lg text-sky-100/85 max-w-2xl mx-auto">
            Replace 6 fragmented tools with one modular, offline-ready campus operating system—featuring
            protected Advisor–Parent Voice, multilingual AI, sports metrics, and automated substitutions.
          </p>
          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <a
              href="#tiers"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-ocean-gradient text-white font-semibold shadow-xl shadow-sky-500/30 hover:scale-[1.02] transition"
            >
              <Layers className="w-4 h-4" /> Explore Platform
            </a>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/20 text-white font-semibold transition"
            >
              Login to Portal <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* 4-Tier Modular Showcase */}
      <section id="tiers" className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="font-display font-bold text-2xl sm:text-3xl text-[#071F38]">
            4-Tier Modular Packaging — Zero Software Bloat
          </h2>
          <p className="mt-2 text-sm sm:text-base text-slate-600">
            Activate only the packs your school needs via tenant feature flags. All 25 modules share one unified database.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {MODULE_TIERS.map((tier) => {
            const tierMods = MODULES.filter((m) => m.tier === tier.id);
            return (
              <div
                key={tier.id}
                className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card flex flex-col justify-between hover:-translate-y-1 transition-all"
              >
                <div>
                  <span className="inline-block px-2.5 py-1 rounded-full text-[11px] font-bold bg-sky-50 text-sky-700 border border-sky-200">
                    {tier.badge}
                  </span>
                  <h3 className="mt-3 font-display font-bold text-lg text-[#071F38]">{tier.name}</h3>
                  <p className="mt-1.5 text-xs text-slate-600">{tier.description}</p>
                  <ul className="mt-4 space-y-2 border-t border-slate-100 pt-4">
                    {tierMods.map((mod) => (
                      <li key={mod.key} className="flex items-start gap-2 text-xs text-slate-700">
                        <CheckCircle2 className="w-3.5 h-3.5 text-sky-500 shrink-0 mt-0.5" />
                        <span>{mod.name}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="mt-5 pt-3 border-t border-slate-100 text-[11px] font-semibold text-sky-600">
                  {tierMods.length} Modules Included
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Interactive 7-Role Preview */}
      <section className="bg-white border-y border-blue-100 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center max-w-2xl mx-auto mb-10">
            <h2 className="font-display font-bold text-2xl sm:text-3xl text-[#071F38]">
              Tailored Workspaces for All 7 School Roles
            </h2>
            <p className="mt-2 text-sm text-slate-600">
              Strict RBAC isolation ensures every stakeholder sees only their authorized modules and analytics.
            </p>
          </div>

          <div className="flex flex-wrap justify-center gap-2 mb-8">
            {ROLE_PREVIEWS.map((rp) => (
              <button
                key={rp.key}
                onClick={() => setActiveRole(rp)}
                className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all ${
                  activeRole.key === rp.key
                    ? 'bg-ocean-gradient text-white shadow-md shadow-sky-500/25'
                    : 'bg-[#F0F6FC] text-[#1B365D] hover:bg-blue-100'
                }`}
              >
                {rp.label}
              </button>
            ))}
          </div>

          <div className="bg-navy-gradient text-white rounded-2xl p-8 max-w-4xl mx-auto shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-[#29D8FF]">
                {activeRole.label} Portal Preview
              </span>
              <h3 className="mt-1 font-display font-bold text-2xl">{activeRole.title}</h3>
              <p className="mt-2 text-sm text-sky-100/85 max-w-xl">{activeRole.desc}</p>
              <ul className="mt-4 space-y-2">
                {activeRole.bullets.map((b) => (
                  <li key={b} className="flex items-center gap-2 text-xs text-sky-100">
                    <ShieldCheck className="w-4 h-4 text-[#29D8FF] shrink-0" /> {b}
                  </li>
                ))}
              </ul>
            </div>
            <Link
              to="/login"
              className="shrink-0 inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-[#29D8FF] text-[#071F38] font-bold text-sm hover:bg-white transition"
            >
              Try {activeRole.label} Demo <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

      {/* 5 Signature Differentiators */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-16">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <h2 className="font-display font-bold text-2xl sm:text-3xl text-[#071F38]">
            5 Signature Differentiators Built for Modern Schools
          </h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {DIFFERENTIATORS.map((d) => {
            const Icon = d.icon;
            return (
              <div key={d.title} className="bg-white rounded-2xl border border-blue-100 p-6 shadow-blue-card">
                <div className="w-11 h-11 rounded-xl bg-ocean-gradient text-white flex items-center justify-center mb-4 shadow-md">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-display font-bold text-lg text-[#071F38]">{d.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{d.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-navy-gradient text-sky-100/80 py-10 border-t border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-2 font-display font-bold text-white text-sm">
            <GraduationCap className="w-4 h-4 text-[#29D8FF]" /> EduPulse K-12 SaaS Platform
          </div>
          <div>Multi-Tenant Architecture · 7-Role RBAC · 25 Modular Packs</div>
        </div>
      </footer>
    </div>
  );
}
