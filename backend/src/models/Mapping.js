// Tenant-scoped relational mappings for ParentStudentMap and TeacherClassMap.
import mongoose from 'mongoose';

const parentStudentMapSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
    parentId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    studentId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    relationship: { type: String, default: 'GUARDIAN' },
  },
  { timestamps: true }
);

const teacherClassMapSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
    teacherId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    classSectionId: { type: mongoose.Schema.Types.ObjectId, ref: 'ClassSection', required: true },
    subject: { type: String, default: '' },
    isClassTeacher: { type: Boolean, default: false },
  },
  { timestamps: true }
);

export const ParentStudentMap = mongoose.model('ParentStudentMap', parentStudentMapSchema);
export const TeacherClassMap = mongoose.model('TeacherClassMap', teacherClassMapSchema);
