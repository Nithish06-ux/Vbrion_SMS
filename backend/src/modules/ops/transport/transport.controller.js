// Request handlers for the ops/transport module scoped by req.tenantId.
export const listTransport = async (req, res, next) => {
  try {
    // TODO: Query transport records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'transport', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createTransport = async (req, res, next) => {
  try {
    // TODO: Create transport record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'transport', data: null });
  } catch (err) {
    next(err);
  }
};
