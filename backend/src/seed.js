// Database seed script for initial tenant, default 7 roles, and demo users.
import dotenv from 'dotenv';
import { connectDB } from './config/db.js';

dotenv.config();

const seed = async () => {
  await connectDB();
  // TODO: Seed default Tenant, 7 Roles (ADMIN, PRINCIPAL, HR, OFFICE_ACCOUNTANT, TEACHER, STUDENT, PARENT), and initial admin user.
  console.log('Seed completed.');
  process.exit(0);
};

seed();
