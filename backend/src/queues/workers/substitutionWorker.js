// BullMQ worker for automated teacher substitution scheduling and notifications.
import { Worker } from 'bullmq';

export const startSubstitutionWorker = (connection) =>
  new Worker(
    'substitutions',
    async (job) => {
      // TODO: Process tenant-scoped substitution job (job.data.tenantId).
      return { processed: job.id };
    },
    { connection }
  );
