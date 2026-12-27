// Express routes for the core/notices module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listNotices, createNotices } from './notices.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:notices'));

router.get('/', authorize(...ROLES), listNotices);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createNotices);

export default router;
