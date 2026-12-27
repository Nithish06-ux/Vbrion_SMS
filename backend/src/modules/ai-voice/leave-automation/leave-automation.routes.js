// Express routes for the ai-voice/leave-automation module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listLeaveAutomation, createLeaveAutomation } from './leave-automation.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ai-voice:leave-automation'));

router.get('/', authorize(...ROLES), listLeaveAutomation);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createLeaveAutomation);

export default router;
