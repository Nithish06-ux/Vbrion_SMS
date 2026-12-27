// Redis client configuration for caching and BullMQ job queues.
import Redis from 'ioredis';

let redisClient = null;

export const connectRedis = async () => {
  const url = process.env.REDIS_URL || 'redis://localhost:6379';
  redisClient = new Redis(url, { maxRetriesPerRequest: null });
  return redisClient;
};

export const getRedisClient = () => redisClient;
