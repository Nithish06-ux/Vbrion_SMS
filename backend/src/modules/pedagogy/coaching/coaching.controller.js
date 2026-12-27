// Request handlers for the pedagogy/coaching module scoped by req.tenantId.
export const listCoaching = async (req, res, next) => {
  try {
    // TODO: Query coaching records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'coaching', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createCoaching = async (req, res, next) => {
  try {
    // TODO: Create coaching record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'coaching', data: null });
  } catch (err) {
    next(err);
  }
};
