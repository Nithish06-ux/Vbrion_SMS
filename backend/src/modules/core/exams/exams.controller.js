// Request handlers for the core/exams module scoped by req.tenantId.
export const listExams = async (req, res, next) => {
  try {
    // TODO: Query exams records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'exams', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createExams = async (req, res, next) => {
  try {
    // TODO: Create exams record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'exams', data: null });
  } catch (err) {
    next(err);
  }
};
