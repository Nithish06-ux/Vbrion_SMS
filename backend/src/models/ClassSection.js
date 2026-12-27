// Tenant-scoped ClassSection schema representing grade/class and section groupings.
import mongoose from 'mongoose';

const classSectionSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
    grade: { type: String, required: true },
    section: { type: String, required: true },
    academicYear: { type: String, required: true },
  },
  { timestamps: true }
);

classSectionSchema.index({ tenantId: 1, grade: 1, section: 1, academicYear: 1 }, { unique: true });

export default mongoose.model('ClassSection', classSectionSchema);
