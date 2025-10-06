// ============================================================================
// 010_constraints.cql
// Create constraints and indexes for Latzu Platform
// ============================================================================
//
// Purpose:
// - Unique constraints for key fields
// - Indexes for performance
// - Ensure data integrity
//
// Run: After bootstrap, idempotent (IF NOT EXISTS)
// ============================================================================

// ============================================================================
// UNIQUE CONSTRAINTS (enforced uniqueness + automatic index)
// ============================================================================

// Tenant
CREATE CONSTRAINT tenant_key_unique IF NOT EXISTS
FOR (t:Tenant) REQUIRE t.key IS UNIQUE;

// Meta-model: EntityDef
CREATE CONSTRAINT entity_def_unique IF NOT EXISTS
FOR (e:EntityDef) REQUIRE (e.tenantKey, e.key) IS UNIQUE;

// Meta-model: PropDef
CREATE CONSTRAINT prop_def_unique IF NOT EXISTS
FOR (p:PropDef) REQUIRE (p.tenantKey, p.entityKey, p.key) IS UNIQUE;

// Meta-model: RelDef
CREATE CONSTRAINT rel_def_unique IF NOT EXISTS
FOR (r:RelDef) REQUIRE (r.tenantKey, r.key) IS UNIQUE;

// Meta-model: Policy
CREATE CONSTRAINT policy_unique IF NOT EXISTS
FOR (p:Policy) REQUIRE (p.tenantKey, p.key) IS UNIQUE;

// Business: Person
CREATE CONSTRAINT person_unique IF NOT EXISTS
FOR (p:Person) REQUIRE (p.tenantKey, p.key) IS UNIQUE;

// Business: Context
CREATE CONSTRAINT context_unique IF NOT EXISTS
FOR (c:Context) REQUIRE (c.tenantKey, c.key) IS UNIQUE;

// Business: Event (by ID for global uniqueness)
CREATE CONSTRAINT event_id_unique IF NOT EXISTS
FOR (e:Event) REQUIRE e.id IS UNIQUE;

// ============================================================================
// INDEXES (for query performance)
// ============================================================================

// Tenant indexes
CREATE INDEX tenant_created_at IF NOT EXISTS
FOR (t:Tenant) ON (t.createdAt);

// Person indexes
CREATE INDEX person_tenant_created IF NOT EXISTS
FOR (p:Person) ON (p.tenantKey, p.createdAt);

CREATE INDEX person_email IF NOT EXISTS
FOR (p:Person) ON (p.email);

// Context indexes
CREATE INDEX context_tenant_type IF NOT EXISTS
FOR (c:Context) ON (c.tenantKey, c.type);

CREATE INDEX context_created_at IF NOT EXISTS
FOR (c:Context) ON (c.createdAt);

// Event indexes (critical for performance)
CREATE INDEX event_timestamp IF NOT EXISTS
FOR (e:Event) ON (e.timestamp);

CREATE INDEX event_tenant_timestamp IF NOT EXISTS
FOR (e:Event) ON (e.tenantKey, e.timestamp);

CREATE INDEX event_actor IF NOT EXISTS
FOR (e:Event) ON (e.actorKey);

CREATE INDEX event_correlation IF NOT EXISTS
FOR (e:Event) ON (e.correlationId);

CREATE INDEX event_action IF NOT EXISTS
FOR (e:Event) ON (e.action);

// ============================================================================
// VERIFICATION
// ============================================================================

// Show all constraints
SHOW CONSTRAINTS;

// Show all indexes
SHOW INDEXES;
