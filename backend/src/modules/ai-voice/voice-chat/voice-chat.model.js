// Tenant-scoped Mongoose model placeholder for the ai-voice/voice-chat module.
import mongoose from 'mongoose';

const VoiceChatSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('VoiceChat', VoiceChatSchema);
