// Express routes for the ops/transport module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listTransport, createTransport } from './transport.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:transport'));

router.get('/', authorize(...ROLES), listTransport);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createTransport);

export default router;
