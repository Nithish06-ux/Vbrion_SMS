// Tenant-scoped Mongoose model placeholder for the ai-voice/ai-assistant module.
import mongoose from 'mongoose';

const AiAssistantSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('AiAssistant', AiAssistantSchema);
