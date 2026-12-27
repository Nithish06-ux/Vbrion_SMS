// Request handlers for the pedagogy/lms module scoped by req.tenantId.
export const listLms = async (req, res, next) => {
  try {
    // TODO: Query lms records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'lms', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createLms = async (req, res, next) => {
  try {
    // TODO: Create lms record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'lms', data: null });
  } catch (err) {
    next(err);
  }
};
