// Request handlers for the ai-voice/ai-assistant module scoped by req.tenantId.
export const listAiAssistant = async (req, res, next) => {
  try {
    // TODO: Query ai-assistant records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'ai-assistant', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createAiAssistant = async (req, res, next) => {
  try {
    // TODO: Create ai-assistant record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'ai-assistant', data: null });
  } catch (err) {
    next(err);
  }
};
