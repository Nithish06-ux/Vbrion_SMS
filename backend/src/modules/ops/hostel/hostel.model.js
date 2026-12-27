// Tenant-scoped Mongoose model placeholder for the ops/hostel module.
import mongoose from 'mongoose';

const HostelSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Hostel', HostelSchema);
