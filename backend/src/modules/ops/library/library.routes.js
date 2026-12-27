// Express routes for the ops/library module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listLibrary, createLibrary } from './library.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:library'));

router.get('/', authorize(...ROLES), listLibrary);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createLibrary);

export default router;
