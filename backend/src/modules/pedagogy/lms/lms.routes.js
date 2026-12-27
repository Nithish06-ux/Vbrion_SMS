// Express routes for the pedagogy/lms module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listLms, createLms } from './lms.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('pedagogy:lms'));

router.get('/', authorize(...ROLES), listLms);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createLms);

export default router;
