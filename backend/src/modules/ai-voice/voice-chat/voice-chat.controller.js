// Request handlers for the ai-voice/voice-chat module scoped by req.tenantId.
export const listVoiceChat = async (req, res, next) => {
  try {
    // TODO: Query voice-chat records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'voice-chat', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createVoiceChat = async (req, res, next) => {
  try {
    // TODO: Create voice-chat record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'voice-chat', data: null });
  } catch (err) {
    next(err);
  }
};
