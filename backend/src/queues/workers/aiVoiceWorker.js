// BullMQ worker for AI voice transcription, translation, and TTS processing.
import { Worker } from 'bullmq';

export const startAiVoiceWorker = (connection) =>
  new Worker(
    'ai-voice',
    async (job) => {
      // TODO: Process tenant-scoped AI voice job (job.data.tenantId).
      return { processed: job.id };
    },
    { connection }
  );
