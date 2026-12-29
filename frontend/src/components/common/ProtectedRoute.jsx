// Route guard enforcing authentication, role match, tenant activeModules, and RBAC permission.
import { Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext.jsx';
import { canAccessModule } from '../../config/rbacConfig.js';
import { ShieldAlert } from 'lucide-react';
import DashboardLayout from '../layout/DashboardLayout.jsx';

export default function ProtectedRoute({ allowedRoles, moduleKey, children }) {
  const { user, authReady } = useAuth();
  if (!authReady) return <main role="status" className="p-8">Checking session?</main>;

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/login" replace />;
  }

  if (moduleKey) {
    const isEnabled = user.activeModules?.includes(moduleKey);
    const hasAccess = canAccessModule(user.role, moduleKey);
    if (!isEnabled || !hasAccess) {
      return (
        <DashboardLayout>
          <div className="bg-white rounded-2xl border border-blue-100 p-10 text-center max-w-lg mx-auto mt-12 shadow-blue-card">
            <div className="w-14 h-14 rounded-2xl bg-rose-50 text-rose-600 flex items-center justify-center mx-auto mb-4">
              <ShieldAlert className="w-7 h-7" />
            </div>
            <h2 className="text-xl font-display font-bold text-[#071F38]">Access Restricted</h2>
            <p className="text-sm text-slate-600 mt-2">
              {!isEnabled
                ? 'This module pack is currently disabled for this school tenant. An Admin can enable it in Tenant & Board Config.'
                : `Your current role (${user.role}) does not have permission to view this module.`}
            </p>
          </div>
        </DashboardLayout>
      );
    }
  }

  return children;
}
