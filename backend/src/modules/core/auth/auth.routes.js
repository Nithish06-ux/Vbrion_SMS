// Express routes for the core/auth module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listAuth, createAuth } from './auth.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:auth'));

router.get('/', authorize(...ROLES), listAuth);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createAuth);

export default router;
