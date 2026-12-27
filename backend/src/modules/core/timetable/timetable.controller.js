// Request handlers for the core/timetable module scoped by req.tenantId.
export const listTimetable = async (req, res, next) => {
  try {
    // TODO: Query timetable records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'timetable', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createTimetable = async (req, res, next) => {
  try {
    // TODO: Create timetable record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'timetable', data: null });
  } catch (err) {
    next(err);
  }
};
