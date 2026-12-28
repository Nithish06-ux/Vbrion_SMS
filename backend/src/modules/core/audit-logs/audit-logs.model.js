// Tenant-scoped immutable AuditLog model delegate via Prisma PostgreSQL.
import { prisma } from '../../../config/db.js';

export default prisma.auditLog;
