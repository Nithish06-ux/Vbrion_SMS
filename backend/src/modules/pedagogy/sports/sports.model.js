// Tenant-scoped Mongoose model placeholder for the pedagogy/sports module.
import mongoose from 'mongoose';

const SportsSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Sports', SportsSchema);
