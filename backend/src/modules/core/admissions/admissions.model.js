// Tenant-scoped Mongoose model placeholder for the core/admissions module.
import mongoose from 'mongoose';

const AdmissionsSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Admissions', AdmissionsSchema);
