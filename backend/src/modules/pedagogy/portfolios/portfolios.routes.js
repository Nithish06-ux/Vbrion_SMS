// Express routes for the pedagogy/portfolios module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listPortfolios, createPortfolios } from './portfolios.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('pedagogy:portfolios'));

router.get('/', authorize(...ROLES), listPortfolios);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createPortfolios);

export default router;
