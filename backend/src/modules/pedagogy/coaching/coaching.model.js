// Tenant-scoped Mongoose model placeholder for the pedagogy/coaching module.
import mongoose from 'mongoose';

const CoachingSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Coaching', CoachingSchema);
