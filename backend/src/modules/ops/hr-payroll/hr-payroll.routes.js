// Express routes for the ops/hr-payroll module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listHrPayroll, createHrPayroll } from './hr-payroll.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ops:hr-payroll'));

router.get('/', authorize(...ROLES), listHrPayroll);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createHrPayroll);

export default router;
