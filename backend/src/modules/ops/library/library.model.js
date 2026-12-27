// Tenant-scoped Mongoose model placeholder for the ops/library module.
import mongoose from 'mongoose';

const LibrarySchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Library', LibrarySchema);
