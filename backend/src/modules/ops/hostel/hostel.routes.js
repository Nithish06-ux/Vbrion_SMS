// Express routes for the ops/hostel module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listHostel, createHostel } from './hostel.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:hostel'));

router.get('/', authorize(...ROLES), listHostel);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createHostel);

export default router;
