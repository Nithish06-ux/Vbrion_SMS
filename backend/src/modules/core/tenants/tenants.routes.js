// Express routes for the core/tenants module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listTenants, createTenants } from './tenants.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:tenants'));

router.get('/', authorize(...ROLES), listTenants);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createTenants);

export default router;
