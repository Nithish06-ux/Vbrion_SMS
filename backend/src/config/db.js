// PostgreSQL connection manager using Prisma Client.
import { PrismaClient } from '@prisma/client';

const globalForPrisma = globalThis;

export const prisma = globalForPrisma.__prisma || new PrismaClient();

if (process.env.NODE_ENV !== 'production') {
  globalForPrisma.__prisma = prisma;
}

export const connectDB = async () => {
  await prisma.$connect();
  console.log('Connected to PostgreSQL via Prisma');
};

export const disconnectDB = async () => {
  await prisma.$disconnect();
};
