// Express routes for the ai-voice/ai-assistant module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listAiAssistant, createAiAssistant } from './ai-assistant.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ai-voice:ai-assistant'));

router.get('/', authorize(...ROLES), listAiAssistant);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createAiAssistant);

export default router;
