// Request handlers for the ai-voice/translation-tts module scoped by req.tenantId.
export const listTranslationTts = async (req, res, next) => {
  try {
    // TODO: Query translation-tts records filtered by { tenantId: req.tenantId }.
    res.json({ tenantId: req.tenantId, module: 'translation-tts', data: [] });
  } catch (err) {
    next(err);
  }
};

export const createTranslationTts = async (req, res, next) => {
  try {
    // TODO: Create translation-tts record with { ...req.body, tenantId: req.tenantId }.
    res.status(201).json({ tenantId: req.tenantId, module: 'translation-tts', data: null });
  } catch (err) {
    next(err);
  }
};
