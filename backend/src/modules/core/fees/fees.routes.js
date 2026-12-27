// Express routes for the core/fees module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listFees, createFees } from './fees.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:fees'));

router.get('/', authorize(...ROLES), listFees);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createFees);

export default router;
