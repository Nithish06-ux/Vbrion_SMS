// Request handlers for the ops/hr-payroll module scoped by req.tenantId.
export const listHrPayroll = async (req, res, next) => {
  try {
    // TODO: Query hr-payroll records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'hr-payroll', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createHrPayroll = async (req, res, next) => {
  try {
    // TODO: Create hr-payroll record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'hr-payroll', data: null });
  } catch (err) {
    next(err);
  }
};
