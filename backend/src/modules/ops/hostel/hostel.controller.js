// Request handlers for the ops/hostel module scoped by req.tenantId.
export const listHostel = async (req, res, next) => {
  try {
    // TODO: Query hostel records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'hostel', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createHostel = async (req, res, next) => {
  try {
    // TODO: Create hostel record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'hostel', data: null });
  } catch (err) {
    next(err);
  }
};
