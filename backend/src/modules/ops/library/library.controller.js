// Request handlers for the ops/library module scoped by req.tenantId.
export const listLibrary = async (req, res, next) => {
  try {
    // TODO: Query library records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'library', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createLibrary = async (req, res, next) => {
  try {
    // TODO: Create library record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'library', data: null });
  } catch (err) {
    next(err);
  }
};
