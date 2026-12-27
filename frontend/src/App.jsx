// Root application router wiring public pages, 7 RBAC-protected dashboards, and all 25 modules.
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.jsx';
import { SocketProvider } from './context/SocketContext.jsx';
import ProtectedRoute from './components/common/ProtectedRoute.jsx';
import LandingPage from './pages/LandingPage.jsx';
import Login from './pages/auth/Login.jsx';
import AdminDashboard from './pages/dashboards/AdminDashboard.jsx';
import PrincipalDashboard from './pages/dashboards/PrincipalDashboard.jsx';
import HrDashboard from './pages/dashboards/HrDashboard.jsx';
import OfficeDashboard from './pages/dashboards/OfficeDashboard.jsx';
import TeacherDashboard from './pages/dashboards/TeacherDashboard.jsx';
import StudentDashboard from './pages/dashboards/StudentDashboard.jsx';
import ParentDashboard from './pages/dashboards/ParentDashboard.jsx';
import ModuleWorkspace from './pages/modules/ModuleWorkspace.jsx';
import AuditLogsPage from './pages/modules/AuditLogsPage.jsx';
import { MODULES } from './config/modules.js';

export default function App() {
  return (
    <AuthProvider>
      <SocketProvider>
        <BrowserRouter>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<Login />} />

            {/* 7 Unique Role Dashboards */}
            <Route
              path="/dashboard/admin"
              element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/principal"
              element={
                <ProtectedRoute allowedRoles={['PRINCIPAL']}>
                  <PrincipalDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/hr"
              element={
                <ProtectedRoute allowedRoles={['HR']}>
                  <HrDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/office"
              element={
                <ProtectedRoute allowedRoles={['OFFICE_ACCOUNTANT']}>
                  <OfficeDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/teacher"
              element={
                <ProtectedRoute allowedRoles={['TEACHER']}>
                  <TeacherDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/student"
              element={
                <ProtectedRoute allowedRoles={['STUDENT']}>
                  <StudentDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/parent"
              element={
                <ProtectedRoute allowedRoles={['PARENT']}>
                  <ParentDashboard />
                </ProtectedRoute>
              }
            />

            {/* Dedicated Audit Logs & Compliance Module */}
            <Route
              path="/modules/audit_logs"
              element={
                <ProtectedRoute moduleKey="audit_logs">
                  <AuditLogsPage />
                </ProtectedRoute>
              }
            />

            {/* Explicit Routes for All Modules with RBAC + Feature-Flag Protection */}
            {MODULES.filter((m) => m.key !== 'audit_logs').map((mod) => (
              <Route
                key={mod.key}
                path={mod.route}
                element={
                  <ProtectedRoute moduleKey={mod.key}>
                    <ModuleWorkspace moduleKey={mod.key} />
                  </ProtectedRoute>
                }
              />
            ))}

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </SocketProvider>
    </AuthProvider>
  );
}
