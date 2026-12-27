// Tenant-scoped Role schema defining permissions for the 7 system roles.
import mongoose from 'mongoose';

const roleSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
    name: {
      type: String,
      enum: ['ADMIN', 'PRINCIPAL', 'HR', 'OFFICE_ACCOUNTANT', 'TEACHER', 'STUDENT', 'PARENT'],
      required: true,
    },
    permissions: { type: [String], default: [] },
  },
  { timestamps: true }
);

roleSchema.index({ tenantId: 1, name: 1 }, { unique: true });

export default mongoose.model('Role', roleSchema);
