// Tenant-scoped Mongoose model placeholder for the core/timetable module.
import mongoose from 'mongoose';

const TimetableSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
  },
  { timestamps: true }
);

export default mongoose.model('Timetable', TimetableSchema);
