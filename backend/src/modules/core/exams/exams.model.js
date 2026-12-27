// Tenant-scoped Mongoose model placeholder for the core/exams module.
import mongoose from 'mongoose';

const ExamsSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Exams', ExamsSchema);
