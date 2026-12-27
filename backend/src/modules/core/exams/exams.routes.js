// Express routes for the core/exams module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listExams, createExams } from './exams.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:exams'));

router.get('/', authorize(...ROLES), listExams);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createExams);

export default router;
