// Tenant-scoped User model delegate supporting all 7 roles via Prisma PostgreSQL.
import { prisma } from '../config/db.js';

export default prisma.user;
