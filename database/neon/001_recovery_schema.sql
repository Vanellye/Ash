-- ASH Foundry Neon recovery target schema.
-- Apply only to a newly provisioned Neon recovery database.
-- This is a recovery copy, not an application primary. Do not expose this
-- database to application write paths.
CREATE SCHEMA IF NOT EXISTS ash_recovery;

CREATE TABLE IF NOT EXISTS ash_recovery.snapshot_manifest (
  snapshot_id uuid PRIMARY KEY,
  source_system text NOT NULL CHECK (source_system = 'supabase'),
  source_project text NOT NULL,
  schema_version text NOT NULL,
  captured_at timestamptz NOT NULL,
  completed_at timestamptz,
  status text NOT NULL CHECK (status IN ('started','completed','failed','verified')),
  table_counts jsonb NOT NULL DEFAULT '{}'::jsonb,
  content_sha256 text,
  notes text
);

CREATE TABLE IF NOT EXISTS ash_recovery.catalog_plugins (
  source_id text PRIMARY KEY,
  slug text NOT NULL,
  name text NOT NULL,
  description text,
  status text NOT NULL,
  metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
  source_updated_at timestamptz,
  snapshot_id uuid NOT NULL REFERENCES ash_recovery.snapshot_manifest(snapshot_id),
  copied_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ash_recovery.catalog_docs (
  source_id text PRIMARY KEY,
  plugin_source_id text NOT NULL,
  title text NOT NULL,
  body text NOT NULL,
  status text NOT NULL,
  source_updated_at timestamptz,
  snapshot_id uuid NOT NULL REFERENCES ash_recovery.snapshot_manifest(snapshot_id),
  copied_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS catalog_plugins_slug_idx
  ON ash_recovery.catalog_plugins (slug);
CREATE INDEX IF NOT EXISTS catalog_docs_plugin_idx
  ON ash_recovery.catalog_docs (plugin_source_id);

-- Recommended grants after creating provider roles:
-- REVOKE ALL ON SCHEMA ash_recovery FROM PUBLIC;
-- GRANT USAGE ON SCHEMA ash_recovery TO ash_recovery_writer, ash_recovery_reader;
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA ash_recovery TO ash_recovery_writer;
-- GRANT SELECT ON ALL TABLES IN SCHEMA ash_recovery TO ash_recovery_reader;
-- Do not grant this schema to the application runtime role.
