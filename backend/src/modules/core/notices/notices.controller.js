// Request handlers for the core/notices module scoped by req.tenantId.
export const listNotices = async (req, res, next) => {
  try {
    // TODO: Query notices records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'notices', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createNotices = async (req, res, next) => {
  try {
    // TODO: Create notices record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'notices', data: null });
  } catch (err) {
    next(err);
  }
};
