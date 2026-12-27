// Tenant-scoped Mongoose model placeholder for the core/fees module.
import mongoose from 'mongoose';

const FeesSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Fees', FeesSchema);
