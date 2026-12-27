// Request handlers for the core/admissions module scoped by req.tenantId.
export const listAdmissions = async (req, res, next) => {
  try {
    // TODO: Query admissions records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'admissions', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createAdmissions = async (req, res, next) => {
  try {
    // TODO: Create admissions record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'admissions', data: null });
  } catch (err) {
    next(err);
  }
};
