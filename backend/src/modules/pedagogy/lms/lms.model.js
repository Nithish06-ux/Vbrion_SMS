// Tenant-scoped Mongoose model placeholder for the pedagogy/lms module.
import mongoose from 'mongoose';

const LmsSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Lms', LmsSchema);
