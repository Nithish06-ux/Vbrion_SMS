// Tenant-scoped Mongoose model placeholder for the ai-voice/leave-automation module.
import mongoose from 'mongoose';

const LeaveAutomationSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('LeaveAutomation', LeaveAutomationSchema);
