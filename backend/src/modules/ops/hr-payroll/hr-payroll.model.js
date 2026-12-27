// Tenant-scoped Mongoose model placeholder for the ops/hr-payroll module.
import mongoose from 'mongoose';

const HrPayrollSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('HrPayroll', HrPayrollSchema);
