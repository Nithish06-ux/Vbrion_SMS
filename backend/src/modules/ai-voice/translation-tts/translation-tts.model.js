// Tenant-scoped Mongoose model placeholder for the ai-voice/translation-tts module.
import mongoose from 'mongoose';

const TranslationTtsSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('TranslationTts', TranslationTtsSchema);
