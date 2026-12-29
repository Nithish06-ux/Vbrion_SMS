"""Auth and user management extensions: email_verified_at on users, profile_image_url on platform_admins, platform_refresh_sessions.

Revision ID: 0006_auth_user_mgmt
Revises: 0005_phase5_lms_comms_ai
Create Date: 2026-12-29
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0006_auth_user_mgmt"
down_revision: Union[str, None] = "0005_phase5_lms_comms_ai"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE sms.users
            ADD COLUMN IF NOT EXISTS email_verified_at timestamptz;

        ALTER TABLE sms.platform_admins
            ADD COLUMN IF NOT EXISTS profile_image_url text;

        CREATE TABLE IF NOT EXISTS sms.platform_refresh_sessions (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            platform_admin_id uuid NOT NULL REFERENCES sms.platform_admins(id) ON DELETE CASCADE,
            token_digest bytea NOT NULL UNIQUE,
            device_info varchar(200),
            ip_address inet,
            user_agent text,
            rotated_from_id uuid,
            issued_at timestamptz NOT NULL DEFAULT now(),
            expires_at timestamptz NOT NULL,
            revoked_at timestamptz,
            CHECK (expires_at > issued_at),
            CHECK (revoked_at IS NULL OR revoked_at >= issued_at)
        );

        CREATE INDEX IF NOT EXISTS platform_refresh_sessions_admin_idx
            ON sms.platform_refresh_sessions (platform_admin_id);

        -- Keep platform admin sessions strictly inaccessible to school runtime role
        REVOKE ALL ON sms.platform_refresh_sessions FROM sms_backend_runtime;
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS sms.platform_refresh_sessions;")
    op.execute("ALTER TABLE sms.platform_admins DROP COLUMN IF EXISTS profile_image_url;")
    op.execute("ALTER TABLE sms.users DROP COLUMN IF EXISTS email_verified_at;")
