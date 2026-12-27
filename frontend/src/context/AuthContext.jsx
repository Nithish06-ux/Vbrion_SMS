// Authentication and tenant feature-flag context supporting 7-role demo switching and Parent multi-child state.
import { createContext, useContext, useState } from 'react';
import { ALL_MODULE_KEYS, CORE_MODULE_KEYS, MODULES } from '../config/modules.js';
import { RBAC_MATRIX } from '../config/rbacConfig.js';
import { DEMO_USERS, PARENT_CHILDREN } from '../data/mockData.js';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('edupulse_auth');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [selectedChildId, setSelectedChildId] = useState(PARENT_CHILDREN[0].id);

  const loginWithRole = (roleKey) => {
    const baseUser = DEMO_USERS[roleKey] || DEMO_USERS.ADMIN;
    const payload = {
      ...baseUser,
      token: `mock-jwt-${roleKey.toLowerCase()}-${Date.now()}`,
      activeModules: ALL_MODULE_KEYS,
      permissions: RBAC_MATRIX[roleKey] || {},
    };
    localStorage.setItem('edupulse_auth', JSON.stringify(payload));
    localStorage.setItem('token', payload.token);
    localStorage.setItem('tenantId', payload.tenantId);
    setUser(payload);
    return payload;
  };

  const loginWithCredentials = (email) => {
    const matched = Object.values(DEMO_USERS).find(
      (u) => u.email.toLowerCase() === email.trim().toLowerCase()
    );
    return loginWithRole(matched ? matched.role : 'ADMIN');
  };

  const toggleModule = (moduleKey) => {
    if (!user || CORE_MODULE_KEYS.includes(moduleKey)) return;
    const exists = user.activeModules.includes(moduleKey);
    const updatedModules = exists
      ? user.activeModules.filter((k) => k !== moduleKey)
      : [...user.activeModules, moduleKey];
    const updated = { ...user, activeModules: updatedModules };
    localStorage.setItem('edupulse_auth', JSON.stringify(updated));
    setUser(updated);
  };

  const toggleTier = (tierId, enable) => {
    if (!user || tierId === 'core') return;
    const tierKeys = MODULES.filter((m) => m.tier === tierId).map((m) => m.key);
    const updatedModules = enable
      ? Array.from(new Set([...user.activeModules, ...tierKeys]))
      : user.activeModules.filter((k) => !tierKeys.includes(k));
    const updated = { ...user, activeModules: updatedModules };
    localStorage.setItem('edupulse_auth', JSON.stringify(updated));
    setUser(updated);
  };

  const logout = () => {
    localStorage.removeItem('edupulse_auth');
    localStorage.removeItem('token');
    localStorage.removeItem('tenantId');
    setUser(null);
  };

  const selectedChild =
    PARENT_CHILDREN.find((c) => c.id === selectedChildId) || PARENT_CHILDREN[0];

  return (
    <AuthContext.Provider
      value={{
        user,
        setUser,
        loginWithRole,
        loginWithCredentials,
        toggleModule,
        toggleTier,
        logout,
        childrenList: PARENT_CHILDREN,
        selectedChild,
        setSelectedChildId,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
