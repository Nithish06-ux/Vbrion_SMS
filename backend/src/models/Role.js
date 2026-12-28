// Tenant-scoped Role model delegate defining permissions for the 7 system roles via Prisma PostgreSQL.
import { prisma } from '../config/db.js';

export default prisma.role;
