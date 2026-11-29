# Databricks notebook source
# ASH Foundry sanitized catalog analytics ingestion.
# Requires an administrator-provisioned Unity Catalog schema and secret scope.
# This notebook is intentionally read-only against Supabase/Neon.

from pyspark.sql import functions as F
from pyspark.sql import types as T
from datetime import datetime, timezone

# Configure these as Databricks job parameters; never hard-code credentials.
source_jdbc_url = dbutils.widgets.get("source_jdbc_url")
source_user_secret_scope = dbutils.widgets.get("secret_scope")
source_user_secret_key = dbutils.widgets.get("secret_key")
target_catalog = dbutils.widgets.get("target_catalog")
target_schema = dbutils.widgets.get("target_schema")

source_user = dbutils.secrets.get(source_user_secret_scope, source_user_secret_key)
source_password = dbutils.secrets.get(source_user_secret_scope, "source_password")

# Read only published catalog content. Never select auth.users, user_roles,
# secrets, tokens, or personal authentication information.
plugins = (spark.read.format("jdbc")
    .option("url", source_jdbc_url)
    .option("dbtable", "(select id, slug, name, description, status, updated_at from public.plugins where status in ('published','deprecated')) as p")
    .option("user", source_user)
    .option("password", source_password)
    .option("driver", "org.postgresql.Driver")
    .load())

docs = (spark.read.format("jdbc")
    .option("url", source_jdbc_url)
    .option("dbtable", "(select id, plugin_id, title, body, status, updated_at from public.plugin_docs where status = 'published') as d")
    .option("user", source_user)
    .option("password", source_password)
    .option("driver", "org.postgresql.Driver")
    .load())

run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
for name, frame in [("plugins", plugins), ("plugin_docs", docs)]:
    enriched = (frame
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_snapshot_id", F.lit(run_id)))
    (enriched.write
        .format("delta")
        .mode("append")
        .option("mergeSchema", "false")
        .saveAsTable(f"{target_catalog}.{target_schema}.bronze_{name}"))

# This notebook appends immutable snapshots. Promote curated Silver/Gold models
# only after deduplication, schema checks, and reconciliation with source counts.
print({"snapshot_id": run_id, "plugins": plugins.count(), "plugin_docs": docs.count()})
