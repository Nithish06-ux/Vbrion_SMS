// Express routes for the core/timetable module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listTimetable, createTimetable } from './timetable.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:timetable'));

router.get('/', authorize(...ROLES), listTimetable);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createTimetable);

export default router;
