// Tenant-scoped Mongoose model placeholder for the core/notices module.
import mongoose from 'mongoose';

const NoticesSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Notices', NoticesSchema);
