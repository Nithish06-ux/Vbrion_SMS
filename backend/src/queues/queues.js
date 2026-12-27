// BullMQ queue definitions for background alerts, substitutions, PDFs, and AI voice jobs.
import { Queue } from 'bullmq';
import { getRedisClient } from '../config/redis.js';

export const createQueues = () => {
  const connection = getRedisClient();
  return {
    alertQueue: new Queue('alerts', { connection }),
    substitutionQueue: new Queue('substitutions', { connection }),
    pdfQueue: new Queue('pdfs', { connection }),
    aiVoiceQueue: new Queue('ai-voice', { connection }),
  };
};
