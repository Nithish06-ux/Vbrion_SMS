// Elevated card wrapper for Recharts visualizations with consistent header styling.
export default function ChartCard({ title, subtitle, action, children, className = '' }) {
  return (
    <div className={`bg-white rounded-2xl border border-blue-100 p-5 shadow-blue-card flex flex-col ${className}`}>
      <div className="flex items-start justify-between gap-3 mb-4">
        <div>
          <h3 className="text-base font-display font-bold text-[#071F38]">{title}</h3>
          {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
        </div>
        {action && <div>{action}</div>}
      </div>
      <div className="flex-1 min-h-[240px] w-full">{children}</div>
    </div>
  );
}
