// Express routes for the pedagogy/leadership module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listLeadership, createLeadership } from './leadership.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('pedagogy:leadership'));

router.get('/', authorize(...ROLES), listLeadership);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createLeadership);

export default router;
