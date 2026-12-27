// Tenant-scoped Mongoose model placeholder for the ai-voice/early-warning module.
import mongoose from 'mongoose';

const EarlyWarningSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('EarlyWarning', EarlyWarningSchema);
