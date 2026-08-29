CREATE SCHEMA IF NOT EXISTS governance;
CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS governance.dataset_registry (
  dataset_name TEXT PRIMARY KEY,
  owner_team TEXT NOT NULL,
  classification TEXT NOT NULL,
  retention_days INTEGER NOT NULL CHECK (retention_days > 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS governance.quality_result (
  id BIGSERIAL PRIMARY KEY,
  event_id UUID NOT NULL,
  dataset_name TEXT NOT NULL,
  quality_score INTEGER NOT NULL CHECK (quality_score BETWEEN 0 AND 100),
  status TEXT NOT NULL CHECK (status IN ('accepted', 'quarantined')),
  issues JSONB NOT NULL DEFAULT '[]'::jsonb,
  evaluated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS governance.audit_log (
  id BIGSERIAL PRIMARY KEY,
  event_id UUID,
  action TEXT NOT NULL,
  actor TEXT NOT NULL,
  payload JSONB NOT NULL,
  happened_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO governance.dataset_registry (dataset_name, owner_team, classification, retention_days)
VALUES ('customer_events', 'Data Platform', 'pii', 730)
ON CONFLICT (dataset_name) DO NOTHING;

CREATE TABLE IF NOT EXISTS warehouse.fact_customer_event (
  event_id UUID PRIMARY KEY,
  customer_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  occurred_at TIMESTAMPTZ NOT NULL,
  quality_score INTEGER NOT NULL,
  classifications JSONB NOT NULL,
  loaded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
