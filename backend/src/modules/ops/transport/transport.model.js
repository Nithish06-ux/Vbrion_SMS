// Tenant-scoped Mongoose model placeholder for the ops/transport module.
import mongoose from 'mongoose';

const TransportSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Transport', TransportSchema);
