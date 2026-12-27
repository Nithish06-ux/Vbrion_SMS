// Request handlers for the core/auth module scoped by req.tenantId.
export const listAuth = async (req, res, next) => {
  try {
    // TODO: Query auth records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'auth', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createAuth = async (req, res, next) => {
  try {
    // TODO: Create auth record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'auth', data: null });
  } catch (err) {
    next(err);
  }
};
