// Express routes for the pedagogy/sports module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listSports, createSports } from './sports.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('pedagogy:sports'));

router.get('/', authorize(...ROLES), listSports);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createSports);

export default router;
