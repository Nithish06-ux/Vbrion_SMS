// Tenant-scoped Mongoose model placeholder for the core/attendance module.
import mongoose from 'mongoose';

const AttendanceSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Attendance', AttendanceSchema);
