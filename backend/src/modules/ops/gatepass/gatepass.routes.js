// Express routes for the ops/gatepass module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listGatepass, createGatepass } from './gatepass.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:gatepass'));

router.get('/', authorize(...ROLES), listGatepass);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createGatepass);

export default router;
