// Request handlers for the core/attendance module scoped by req.tenantId.
export const listAttendance = async (req, res, next) => {
  try {
    // TODO: Query attendance records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'attendance', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createAttendance = async (req, res, next) => {
  try {
    // TODO: Create attendance record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'attendance', data: null });
  } catch (err) {
    next(err);
  }
};
