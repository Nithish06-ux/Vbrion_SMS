// Request handlers for the pedagogy/sports module scoped by req.tenantId.
export const listSports = async (req, res, next) => {
  try {
    // TODO: Query sports records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'sports', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createSports = async (req, res, next) => {
  try {
    // TODO: Create sports record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'sports', data: null });
  } catch (err) {
    next(err);
  }
};
