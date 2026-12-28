// Tenant-scoped relational mapping delegates for ParentStudentMap and TeacherClassMap via Prisma PostgreSQL.
import { prisma } from '../config/db.js';

export const ParentStudentMap = prisma.parentStudentMap;
export const TeacherClassMap = prisma.teacherClassMap;
