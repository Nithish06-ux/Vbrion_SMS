// Express routes for the ops/inventory module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listInventory, createInventory } from './inventory.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:inventory'));

router.get('/', authorize(...ROLES), listInventory);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createInventory);

export default router;
