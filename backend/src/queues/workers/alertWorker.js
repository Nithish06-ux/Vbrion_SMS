// BullMQ worker for dispatching tenant-scoped real-time and notification alerts.
import { Worker } from 'bullmq';

export const startAlertWorker = (connection) =>
  new Worker(
    'alerts',
    async (job) => {
      // TODO: Process tenant-scoped alert job (job.data.tenantId).
      return { processed: job.id };
    },
    { connection }
  );
