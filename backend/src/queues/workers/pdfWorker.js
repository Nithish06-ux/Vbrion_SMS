// BullMQ worker for asynchronous PDF generation (report cards, fee receipts, certificates).
import { Worker } from 'bullmq';

export const startPdfWorker = (connection) =>
  new Worker(
    'pdfs',
    async (job) => {
      // TODO: Process tenant-scoped PDF generation job (job.data.tenantId).
      return { processed: job.id };
    },
    { connection }
  );
