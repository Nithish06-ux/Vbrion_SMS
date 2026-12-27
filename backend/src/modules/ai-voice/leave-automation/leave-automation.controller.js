// Request handlers for the ai-voice/leave-automation module scoped by req.tenantId.
export const listLeaveAutomation = async (req, res, next) => {
  try {
    // TODO: Query leave-automation records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'leave-automation', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createLeaveAutomation = async (req, res, next) => {
  try {
    // TODO: Create leave-automation record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'leave-automation', data: null });
  } catch (err) {
    next(err);
  }
};
