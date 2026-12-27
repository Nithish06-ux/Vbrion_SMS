// Express routes for the ai-voice/voice-chat module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listVoiceChat, createVoiceChat } from './voice-chat.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ai-voice:voice-chat'));

router.get('/', authorize(...ROLES), listVoiceChat);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createVoiceChat);

export default router;
