// Gradient KPI stat card component for role dashboards.
import { TrendingUp, TrendingDown } from 'lucide-react';

export default function StatCard({ title, value, subtitle, trend, trendUp = true, icon: Icon, variant = 'blue' }) {
  const gradients = {
    blue: 'from-[#0EA5E9] to-[#2563EB]',
    navy: 'from-[#071F38] to-[#1B365D]',
    cyan: 'from-[#0284C7] to-[#06B6D4]',
    indigo: 'from-[#1D4ED8] to-[#4338CA]',
  };

  return (
    <div className="bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card hover:-translate-y-0.5 transition-all duration-200">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
          <h3 className="mt-2 text-2xl font-display font-bold text-[#071F38]">{value}</h3>
          {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${gradients[variant] || gradients.blue} flex items-center justify-center text-white shadow-md shrink-0`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      {trend && (
        <div className="mt-3 pt-3 border-t border-slate-100 flex items-center gap-1.5 text-xs font-medium">
          {trendUp ? (
            <TrendingUp className="w-3.5 h-3.5 text-emerald-600" />
          ) : (
            <TrendingDown className="w-3.5 h-3.5 text-rose-600" />
          )}
          <span className={trendUp ? 'text-emerald-600' : 'text-rose-600'}>{trend}</span>
          <span className="text-slate-400">vs last month</span>
        </div>
      )}
    </div>
  );
}
