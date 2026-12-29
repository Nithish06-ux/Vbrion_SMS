// Real FastAPI JWT/Cookie authentication context supporting 8 roles, RBAC permissions, and tenant module flags.
import { createContext, useContext, useEffect, useState } from 'react';
import axiosClient from '../api/axiosClient.js';
import { CORE_MODULE_KEYS, MODULES } from '../config/modules.js';
import { RBAC_MATRIX } from '../config/rbacConfig.js';


const AuthContext = createContext(null);

const BACKEND_ROLE_MAP = {
  super_admin: 'SUPER_ADMIN',
  admin: 'ADMIN',
  principal: 'PRINCIPAL',
  hr: 'HR',
  office: 'OFFICE_ACCOUNTANT',
  teacher: 'TEACHER',
  student: 'STUDENT',
  parent: 'PARENT',
  driver: 'DRIVER',
};

// Map backend DB module_code values to frontend sidebar module keys
const BACKEND_TO_UI_MODULE = {
  school_settings: 'tenant_settings',
  admissions: 'admissions',
  attendance: 'attendance',
  exams: 'exams',
  fees: 'fees',
  timetable: 'timetable',
  transport: 'transport',
  hostel: 'hostel',
  library: 'library',
  inventory: 'inventory',
  gatepass: 'gatepass',
  hr: 'hr_payroll',
  payroll: 'hr_payroll',
  lms: 'lms',
  lesson_plans: 'lms',
  portfolios: 'portfolios',
  sports: 'sports',
  coaching: 'coaching',
  leadership: 'leadership',
  voice_assistant: 'voice_chat',
  translation: 'tts_translation',
  early_warning: 'early_warning',
  ai_question_papers: 'ai_assistant',
};

const normalizeApiUser = (apiUser) => {
  const primaryRoleCode = apiUser.dashboard_path?.split('/')[1];
  const roleKey = apiUser.is_platform_admin
    ? 'SUPER_ADMIN'
    : BACKEND_ROLE_MAP[primaryRoleCode] || 'UNKNOWN';

  const granted = new Set(apiUser.permissions || []);
  const permission = {
    school_settings: 'school.read', lesson_plans: 'academics.read', portfolios: 'academics.read',
    coaching: 'academics.read', leadership: 'academics.read', gatepass: 'students.read',
    translation: 'notifications.read', voice_assistant: 'ai.use', early_warning: 'ai.review',
    ai_question_papers: 'ai.use',
  };
  const mappedModules = [...new Set([
    ...(apiUser.enabled_modules || [])
      .filter(code => granted.has(permission[code] || code + '.read'))
      .map(code => BACKEND_TO_UI_MODULE[code]).filter(Boolean),
    ...['students.read', 'notifications.read', 'audit.read']
      .map((p, i) => granted.has(p) && ['student_lifecycle', 'notices', 'audit_logs'][i])
      .filter(Boolean),
  ])];

  return {
    id: apiUser.id,
    name: apiUser.full_name,
    full_name: apiUser.full_name,
    email: apiUser.email,
    phone: apiUser.phone,
    role: roleKey,
    backendRoles: apiUser.roles || [],
    backendPermissions: apiUser.permissions || [],
    isPlatformAdmin: Boolean(apiUser.is_platform_admin),
    tenantId: apiUser.tenant_id,
    tenantName: apiUser.school?.display_name || 'Platform Control Plane',
    schoolCode: apiUser.school?.school_code || 'platform',
    board: apiUser.school?.education_board || 'MULTI',
    branches: apiUser.branches || [],
    dashboardPath: apiUser.dashboard_path,
    activeModules: mappedModules,
    permittedModules: mappedModules,
    permissions: RBAC_MATRIX[roleKey] || {},
  };
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [authReady, setAuthReady] = useState(false);
  const [selectedChildId, setSelectedChildId] = useState(null);
  const [family, setFamily] = useState(null);
  const childrenList = family && family.owner === user?.id ? family.children : [];

  useEffect(() => {
    let active = true;
    setFamily(null);
    if (user?.role === 'PARENT') {
      axiosClient.get('/parents/me/children').then(({ data }) => {
        if (active) setFamily({ owner: user.id, children: data });
      }).catch(() => { if (active) setFamily(null); });
    }
    return () => { active = false; };
  }, [user?.id, user?.role]);

  useEffect(() => {
    let active = true;
    const expired = () => { if (active) setUser(null); };
    window.addEventListener('sms:expired', expired);
    axiosClient.get('/auth/me')
      .then(({ data }) => { if (active) setUser(normalizeApiUser(data)); })
      .catch(expired)
      .finally(() => setAuthReady(true));
    return () => { active = false; window.removeEventListener('sms:expired', expired); };
  }, []);

  const login = async ({ school_code, email, password }) => {
    const { data } = await axiosClient.post('/auth/login', {
      school_code,
      email,
      password,
    });
    const normalized = normalizeApiUser(data.user);
    setUser(normalized);
    return normalized;
  };

  const logout = async () => {
    try {
      await axiosClient.post('/auth/logout', {});
    } catch {
      // Clear local session even if server is unreachable
    }
    sessionStorage.removeItem('sms_access_token');
    localStorage.removeItem('edupulse_auth');
    localStorage.removeItem('token');
    localStorage.removeItem('tenantId');
    setUser(null);
  };

  const toggleModule = (moduleKey) => {
    if (!user || CORE_MODULE_KEYS.includes(moduleKey)) return;
    const exists = user.activeModules.includes(moduleKey);
    const updatedModules = exists
      ? user.activeModules.filter((k) => k !== moduleKey)
      : [...user.activeModules, moduleKey];
    const updated = { ...user, activeModules: updatedModules.filter(k => user.permittedModules.includes(k)) };
    setUser(updated);
  };

  const toggleTier = (tierId, enable) => {
    if (!user || tierId === 'core') return;
    const tierKeys = MODULES.filter((m) => m.tier === tierId).map((m) => m.key);
    const updatedModules = enable
      ? Array.from(new Set([...user.activeModules, ...tierKeys]))
      : user.activeModules.filter((k) => !tierKeys.includes(k));
    const updated = { ...user, activeModules: updatedModules.filter(k => user.permittedModules.includes(k)) };
    setUser(updated);
  };

  const selectedChild =
    childrenList.find((c) => c.id === selectedChildId) || childrenList[0];

  return (
    <AuthContext.Provider
      value={{
        user,
        authReady,
        setUser,
        login,
        logout,
        toggleModule,
        toggleTier,
        childrenList,
        selectedChild,
        setSelectedChildId,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
