// Request handlers for the ai-voice/early-warning module scoped by req.tenantId.
export const listEarlyWarning = async (req, res, next) => {
  try {
    // TODO: Query early-warning records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'early-warning', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createEarlyWarning = async (req, res, next) => {
  try {
    // TODO: Create early-warning record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'early-warning', data: null });
  } catch (err) {
    next(err);
  }
};
