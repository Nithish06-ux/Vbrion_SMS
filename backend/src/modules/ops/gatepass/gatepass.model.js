// Tenant-scoped Mongoose model placeholder for the ops/gatepass module.
import mongoose from 'mongoose';

const GatepassSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Gatepass', GatepassSchema);
