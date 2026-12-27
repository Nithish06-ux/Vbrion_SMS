// Tenant-scoped Mongoose model placeholder for the ops/inventory module.
import mongoose from 'mongoose';

const InventorySchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Inventory', InventorySchema);
