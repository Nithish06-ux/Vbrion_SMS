// Express routes for the core/admissions module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listAdmissions, createAdmissions } from './admissions.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:admissions'));

router.get('/', authorize(...ROLES), listAdmissions);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createAdmissions);

export default router;
