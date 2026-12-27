// Express routes for core/audit-logs with tenantId, moduleGuard, and RBAC enforcement.
import { Router } from 'express';
import { authenticate } from '../../../middleware/auth.js';
import { tenantScope } from '../../../middleware/tenantScope.js';
import { moduleGuard } from '../../../middleware/moduleGuard.js';
import { authorize } from '../../../middleware/rbac.js';
import { listAuditLogs, createAuditLog } from './audit-logs.controller.js';

const router = Router();

router.use(authenticate, tenantScope, moduleGuard('core:audit_logs'));

router.get('/', authorize('ADMIN', 'PRINCIPAL', 'HR', 'OFFICE_ACCOUNTANT'), listAuditLogs);
router.post('/', authorize('ADMIN'), createAuditLog);

export default router;
