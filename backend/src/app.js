// Express application setup with global middleware, tenant-scoped routes, and error handling.
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import { errorHandler } from './middleware/errorHandler.js';

const app = express();

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'sms-backend' });
});

// TODO: Mount modular tier routes (core, ops, pedagogy, ai-voice) with auth, tenantScope, rbac, and moduleGuard.

app.use(errorHandler);

export default app;
