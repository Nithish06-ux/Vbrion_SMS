// Database seed script for initial tenant, default 7 roles, and demo users via Prisma PostgreSQL.
import dotenv from 'dotenv';
import bcrypt from 'bcryptjs';
import { connectDB, disconnectDB, prisma } from './config/db.js';

dotenv.config();

const DEFAULT_ROLES = [
  'ADMIN',
  'PRINCIPAL',
  'HR',
  'OFFICE_ACCOUNTANT',
  'TEACHER',
  'STUDENT',
  'PARENT',
];

const seed = async () => {
  await connectDB();

  const tenant = await prisma.tenant.upsert({
    where: { slug: 'demo-school' },
    update: {},
    create: {
      name: 'Demo School',
      slug: 'demo-school',
      enabledModules: [
        'auth',
        'tenants',
        'admissions',
        'attendance',
        'fees',
        'exams',
        'timetable',
        'notices',
        'audit-logs',
      ],
    },
  });

  for (const name of DEFAULT_ROLES) {
    await prisma.role.upsert({
      where: { tenantId_name: { tenantId: tenant.id, name } },
      update: {},
      create: { tenantId: tenant.id, name, permissions: [] },
    });
  }

  const passwordHash = await bcrypt.hash('admin123', 10);
  await prisma.user.upsert({
    where: { tenantId_email: { tenantId: tenant.id, email: 'admin@demo.school' } },
    update: {},
    create: {
      tenantId: tenant.id,
      name: 'System Admin',
      email: 'admin@demo.school',
      passwordHash,
      role: 'ADMIN',
    },
  });

  console.log(`Seed completed for tenant "${tenant.slug}" (${tenant.id}).`);
};

seed()
  .catch((err) => {
    console.error('Seed failed:', err);
    process.exitCode = 1;
  })
  .finally(async () => {
    await disconnectDB();
  });
