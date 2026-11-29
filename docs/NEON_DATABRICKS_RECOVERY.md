# ASH Foundry — Neon Recovery and Databricks Analytics

## Purpose

Keep Supabase PostgreSQL as the only authoritative application database. Neon is a separate recovery target; Databricks is an optional analytical lakehouse. Neither system is allowed to become a second writable application primary.

## Roles and data flow

```
Supabase (authoritative, app reads/writes)
   | scheduled, encrypted, one-way export
   +----> Neon (recovery copy; no application writes)
   |
   +----> Databricks (analytics bronze/silver/gold; optional)
   
Edge Config <- published catalog snapshot only (cache; never source of truth)
```

### Supabase
- Owns users, roles, plugins, plugin_docs and audit_events.
- Admin API writes require Supabase-authenticated admin role.
- Public GPT endpoints remain read-only and return only published/deprecated catalog records and published docs.
- Do not export auth secrets, API keys, password hashes, access tokens, or service-role credentials.

### Neon
- Create a separate Neon project and production branch named `ash-foundry-recovery`.
- Create a dedicated database role `ash_recovery_writer` for scheduled replication and `ash_recovery_reader` for restore verification.
- No application API receives the Neon connection string.
- Restrict ingress where supported; require TLS; store credentials only in provider secret stores.
- Restore drills must use a disposable branch/database and must never promote Neon over Supabase automatically.
- Recovery is not active until a real provider project, credentials, successful initial copy, and restore test are recorded.

### Databricks
- Optional analytics target only. Use a Unity Catalog schema such as `ash_foundry_analytics`.
- Ingest sanitized, versioned snapshots from Supabase or Neon using a read-only source identity.
- Bronze preserves immutable source snapshots and ingestion metadata; Silver normalizes catalog entities; Gold contains aggregate operational metrics.
- Never load credentials or personal authentication data into notebooks, Delta tables, or logs.
- Databricks integration is not active until a workspace, catalog, secret scope, and job identity are provisioned.

### Edge Config
- Cache only a versioned public catalog index. Supabase remains the source of truth.
- Sync only after the source query succeeds and the snapshot passes schema validation.
- Publish atomically with a monotonically increasing version and content hash.
- Empty source means an empty cache; never fabricate catalog records.

## Required secrets (configure in provider UIs; do not commit values)
- `SUPABASE_DATABASE_URL` — server-side source URL, read-only for export jobs where possible.
- `NEON_RECOVERY_DATABASE_URL` — dedicated Neon recovery writer URL.
- `DATABRICKS_HOST`, `DATABRICKS_HTTP_PATH`, `DATABRICKS_TOKEN` — only if Databricks is enabled.
- `EDGE_CONFIG` or the Vercel-managed Edge Config connection variable — only in the app deployment environment.

## Activation checklist
1. Provision Neon project and create recovery database/roles.
2. Store Neon URL in a secure deployment secret store.
3. Run schema compatibility check and an initial sanitized snapshot.
4. Verify row counts and deterministic checksums per table.
5. Run a restore drill to a disposable database; record RPO/RTO.
6. If Databricks is enabled, provision workspace/catalog/secret scope and run the notebook against a read-only export.
7. Connect Edge Config to the actual application and publish a validated catalog snapshot.
8. Verify public API auth, RLS, audit immutability, rate limits, and no cross-provider write path.

## Current state (2026-11-29)
- Supabase project is provisioned; the current catalog tables were observed empty.
- Vercel Edge Config store exists, but the application runtime connection is not configured.
- Neon provider connection is not yet active.
- Databricks Genie availability was reported as disabled by organization policy; no workspace credentials or connection are available.
- Therefore this document is an implementation plan and guardrail, not evidence that a live replica or lakehouse is running.
