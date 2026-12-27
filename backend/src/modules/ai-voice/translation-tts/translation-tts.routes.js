// Express routes for the ai-voice/translation-tts module with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize, ROLES } from '../../../middleware/rbac.js';
import { listTranslationTts, createTranslationTts } from './translation-tts.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('ai-voice:translation-tts'));

router.get('/', authorize(...ROLES), listTranslationTts);
router.post('/', authorize('ADMIN', 'PRINCIPAL'), createTranslationTts);

export default router;
