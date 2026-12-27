// Role-Based Access Control (RBAC) middleware supporting the 7 system roles.
export const ROLES = [
  'ADMIN',
  'PRINCIPAL',
  'HR',
  'OFFICE_ACCOUNTANT',
  'TEACHER',
  'STUDENT',
  'PARENT',
];

export const authorize = (...allowedRoles) => (req, res, next) => {
  if (!req.user || !allowedRoles.includes(req.user.role)) {
    return res.status(403).json({ message: 'Forbidden: insufficient role permissions' });
  }
  return next();
};
