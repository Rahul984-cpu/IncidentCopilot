CREATE TABLE tenants (
    tenant_id TEXT PRIMARY KEY, name TEXT NOT NULL, tier TEXT NOT NULL,
    region TEXT NOT NULL, rate_limit_rpm INTEGER NOT NULL, billing_profile_id TEXT
);
CREATE TABLE billing_profiles (profile_id TEXT PRIMARY KEY, currency TEXT NOT NULL);
CREATE TABLE api_keys (
    key_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL REFERENCES tenants,
    key_prefix TEXT NOT NULL, is_active INTEGER NOT NULL, rotated_at TEXT NOT NULL
);
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL REFERENCES tenants,
    amount_cents INTEGER NOT NULL, discount_code TEXT, status TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE webhook_deliveries (
    delivery_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL REFERENCES tenants,
    order_id TEXT NOT NULL REFERENCES orders, idempotency_key TEXT, http_status INTEGER,
    payload_bytes INTEGER NOT NULL, attempt_count INTEGER NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE observations (field TEXT PRIMARY KEY, value TEXT NOT NULL);
