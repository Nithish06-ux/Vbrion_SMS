// RBAC permission badge displaying the exact permission code and scope qualifier (e.g. "W (pay own)", "R (child)").
import { PERMISSION_META } from '../../config/rbacConfig.js';

export default function PermissionBadge({ code, rawCode }) {
  const baseCode = (rawCode || code || 'R').charAt(0);
  const meta = PERMISSION_META[baseCode] || PERMISSION_META.R;
  const display = rawCode && rawCode.length > 1 ? rawCode : meta.short;

  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold border ${meta.color}`}>
      {display}
    </span>
  );
}
