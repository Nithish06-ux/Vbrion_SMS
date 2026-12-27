// Request handlers for the ops/gatepass module scoped by req.tenantId.
export const listGatepass = async (req, res, next) => {
  try {
    // TODO: Query gatepass records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'gatepass', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createGatepass = async (req, res, next) => {
  try {
    // TODO: Create gatepass record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'gatepass', data: null });
  } catch (err) {
    next(err);
  }
};
