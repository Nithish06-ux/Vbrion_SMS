// Tenant-scoped Mongoose model placeholder for the pedagogy/leadership module.
import mongoose from 'mongoose';

const LeadershipSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Leadership', LeadershipSchema);
