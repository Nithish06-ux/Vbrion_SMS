// Tenant-scoped Mongoose model placeholder for the pedagogy/portfolios module.
import mongoose from 'mongoose';

const PortfoliosSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Portfolios', PortfoliosSchema);
