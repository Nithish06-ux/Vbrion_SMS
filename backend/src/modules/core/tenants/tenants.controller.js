// Request handlers for the core/tenants module scoped by req.tenantId.
export const listTenants = async (req, res, next) => {
  try {
    // TODO: Query tenants records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'tenants', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createTenants = async (req, res, next) => {
  try {
    // TODO: Create tenants record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'tenants', data: null });
  } catch (err) {
    next(err);
  }
};
