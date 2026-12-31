# Vbrion recovery | 31 December 2026

Reviewed local and remote tracking branches, history and both stashes. Started on main ff390fd (origin/main). Created integration/phase3-erp. Applied academic source stash 884835138b580f1650f32ae7a435deac8879e0db without conflicts. Both that stash and generated build stash 376c834 remain intact. No push or merge.

The initial source ended at 0007. Restored 0008 and 0009. Local PostgreSQL reported 108 application tables, 101 with forced RLS. Development and sms_auth_test current revisions match the restored Alembic head 0009_academic_periods. No development data rewrite or downgrade. Redis was unavailable on 6379.

FastAPI pytest on the test database passed 48 tests. Next.js Vitest passed 4 and the production build passed. HTTP checks through the isolated Next.js 5174 proxy to FastAPI 8010 passed login for all eight roles including platform administrator. School academic route counts were admin 26, principal 24, HR 3, office 4, teacher 4, student 4 and parent 4. These are route checks, not visual or keyboard acceptance tests. Existing ports 5173 and 8000 may still run older code.
