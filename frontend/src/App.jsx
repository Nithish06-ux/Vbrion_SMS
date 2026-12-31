import AcademicHome from "./academic/Home";
import AcademicPage from "./academic/Directory";
import DashboardLayout from "./components/layout/DashboardLayout";
import { replaced } from "./academic/Shell";
// Root application router wiring public pages, all 8 RBAC-protected dashboards, User Management, and 25 modules.
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext.jsx";
import { SocketProvider } from "./context/SocketContext.jsx";
import ProtectedRoute from "./components/common/ProtectedRoute.jsx";
import LandingPage from "./pages/LandingPage.jsx";
import Login from "./pages/auth/Login.jsx";
import SuperAdminDashboard from "./pages/dashboards/SuperAdminDashboard.jsx";
import AdminDashboard from "./pages/dashboards/AdminDashboard.jsx";
import PrincipalDashboard from "./pages/dashboards/PrincipalDashboard.jsx";
import HrDashboard from "./pages/dashboards/HrDashboard.jsx";
import OfficeDashboard from "./pages/dashboards/OfficeDashboard.jsx";
import TeacherDashboard from "./pages/dashboards/TeacherDashboard.jsx";
import StudentDashboard from "./pages/dashboards/StudentDashboard.jsx";
import ParentDashboard from "./pages/dashboards/ParentDashboard.jsx";
import UserManagementPage from "./pages/admin/UserManagementPage.jsx";
import ModuleWorkspace from "./pages/modules/ModuleWorkspace.jsx";
import AuditLogsPage from "./pages/modules/AuditLogsPage.jsx";
import { MODULES } from "./config/modules.js";

export default function App() {
  return (
    <AuthProvider>
      <SocketProvider>
        <BrowserRouter>
          <Routes>
            <Route
              path="/academic/:key"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <AcademicPage />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            {Object.entries(replaced).map(([key, page]) => (
              <Route
                key={key}
                path={"/modules/" + key}
                element={<Navigate replace to={"/academic/" + page} />}
              />
            ))}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/admin/overview"
                element={
                  <ProtectedRoute allowedRoles={["ADMIN"]}>
                    <AdminDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/principal/overview"
                element={
                  <ProtectedRoute allowedRoles={["PRINCIPAL"]}>
                    <PrincipalDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/teacher/overview"
                element={
                  <ProtectedRoute allowedRoles={["TEACHER"]}>
                    <TeacherDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/office/overview"
                element={
                  <ProtectedRoute allowedRoles={["OFFICE_ACCOUNTANT"]}>
                    <OfficeDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/hr/overview"
                element={
                  <ProtectedRoute allowedRoles={["HR"]}>
                    <HrDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/student/overview"
                element={
                  <ProtectedRoute allowedRoles={["STUDENT"]}>
                    <StudentDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {process.env.NODE_ENV === "development" && (
              <Route
                path="/parent/overview"
                element={
                  <ProtectedRoute allowedRoles={["PARENT"]}>
                    <ParentDashboard />
                  </ProtectedRoute>
                }
              />
            )}
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<Login />} />

            {/* Canonical 8 Role Dashboard Routes */}
            <Route
              path="/super-admin/dashboard"
              element={
                <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
                  <SuperAdminDashboard />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/dashboard"
              element={
                <ProtectedRoute allowedRoles={["ADMIN"]}>
                  <DashboardLayout>
                    <AcademicPage page="dashboard" />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin/users"
              element={
                <ProtectedRoute allowedRoles={["ADMIN"]}>
                  <UserManagementPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/principal/dashboard"
              element={
                <ProtectedRoute allowedRoles={["PRINCIPAL"]}>
                  <DashboardLayout>
                    <AcademicPage page="dashboard" />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/hr/dashboard"
              element={
                <ProtectedRoute allowedRoles={["HR"]}>
                  <DashboardLayout>
                    <AcademicHome />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/office/dashboard"
              element={
                <ProtectedRoute allowedRoles={["OFFICE_ACCOUNTANT"]}>
                  <DashboardLayout>
                    <AcademicHome />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/teacher/dashboard"
              element={
                <ProtectedRoute allowedRoles={["TEACHER"]}>
                  <DashboardLayout>
                    <AcademicHome />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/student/dashboard"
              element={
                <ProtectedRoute allowedRoles={["STUDENT"]}>
                  <DashboardLayout>
                    <AcademicHome />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/parent/dashboard"
              element={
                <ProtectedRoute allowedRoles={["PARENT"]}>
                  <DashboardLayout>
                    <AcademicHome />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />

            {/* Legacy /dashboard/* redirects preserved for backwards compatibility */}
            <Route
              path="/dashboard/admin"
              element={<Navigate to="/admin/dashboard" replace />}
            />
            <Route
              path="/dashboard/principal"
              element={<Navigate to="/principal/dashboard" replace />}
            />
            <Route
              path="/dashboard/hr"
              element={<Navigate to="/hr/dashboard" replace />}
            />
            <Route
              path="/dashboard/office"
              element={<Navigate to="/office/dashboard" replace />}
            />
            <Route
              path="/dashboard/teacher"
              element={<Navigate to="/teacher/dashboard" replace />}
            />
            <Route
              path="/dashboard/student"
              element={<Navigate to="/student/dashboard" replace />}
            />
            <Route
              path="/dashboard/parent"
              element={<Navigate to="/parent/dashboard" replace />}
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
            {MODULES.filter(
              (m) => m.key !== "audit_logs" && !replaced[m.key],
            ).map((mod) => (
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
