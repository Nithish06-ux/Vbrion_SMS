// Request handlers for the ops/inventory module scoped by req.tenantId.
export const listInventory = async (req, res, next) => {
  try {
    // TODO: Query inventory records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'inventory', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createInventory = async (req, res, next) => {
  try {
    // TODO: Create inventory record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'inventory', data: null });
  } catch (err) {
    next(err);
  }
};
