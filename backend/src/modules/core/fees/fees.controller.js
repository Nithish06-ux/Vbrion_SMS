// Request handlers for the core/fees module scoped by req.tenantId.
export const listFees = async (req, res, next) => {
  try {
    // TODO: Query fees records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'fees', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createFees = async (req, res, next) => {
  try {
    // TODO: Create fees record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'fees', data: null });
  } catch (err) {
    next(err);
  }
};
