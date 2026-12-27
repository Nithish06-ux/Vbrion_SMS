// Tenant-scoped immutable AuditLog Mongoose model for tracking RBAC, financial, and system events.
import mongoose from 'mongoose';

const auditLogSchema = new mongoose.Schema(
  {
    tenantId: { type: mongoose.Schema.Types.ObjectId, ref: 'Tenant', required: true, index: true },
    actorId: { type: mongoose.Schema.Types.ObjectId, ref: 'User', required: true },
    actorRole: { type: String, required: true },
    category: { type: String, required: true },
    moduleKey: { type: String, required: true },
    action: { type: String, required: true },
    target: { type: String, default: '' },
    severity: { type: String, enum: ['INFO', 'WARNING', 'CRITICAL'], default: 'INFO' },
    diff: { type: mongoose.Schema.Types.Mixed, default: {} },
    ipAddress: { type: String, default: '' },
  },
  { timestamps: true }
);

auditLogSchema.index({ tenantId: 1, createdAt: -1 });

export default mongoose.model('AuditLog', auditLogSchema);
