// Express routes for the core/attendance module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listAttendance, createAttendance } from './attendance.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:attendance'));

router.get('/', authorize(...ROLES), listAttendance);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createAttendance);

export default router;
