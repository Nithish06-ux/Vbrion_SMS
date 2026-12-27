// Multi-tenant isolation middleware enforcing tenantId presence on every scoped request.
export const tenantScope = (req, res, next) => {
  const tenantId = req.user?.tenantId || req.headers['x-tenant-id'];
  if (!tenantId) {
    return res.status(400).json({ message: 'Tenant context (tenantId) is required' });
  }
  req.tenantId = tenantId;
  return next();
};
