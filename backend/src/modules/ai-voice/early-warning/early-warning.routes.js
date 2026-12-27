// Express routes for the ai-voice/early-warning module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listEarlyWarning, createEarlyWarning } from './early-warning.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ai-voice:early-warning'));

router.get('/', authorize(...ROLES), listEarlyWarning);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createEarlyWarning);

export default router;
