// ============================================================================
// 030_business_base.cql
// Create base business entities structure
// ============================================================================
//
// Purpose:
// - Define core business node types
// - Common to all tenants
// - Foundation for domain-specific extensions
//
// Run: After meta-model, idempotent
// ============================================================================

// ============================================================================
// BASE BUSINESS ENTITIES
// ============================================================================

// Note: These are the TYPES, not the data.
// Actual Person/Context nodes are created via upsert functions.

// Person: Represents a user, student, teacher, lead, etc.
//   Properties:
//   - tenantKey: string (required)
//   - key: string (required, unique per tenant)
//   - name: string
//   - email: string (optional)
//   - phone: string (optional)
//   - metadata: JSON (flexible extension)
//   - createdAt: datetime
//   - updatedAt: datetime

// Context: Represents a scope/domain (course, organization, project, etc.)
//   Properties:
//   - tenantKey: string (required)
//   - key: string (required, unique per tenant)
//   - name: string
//   - type: string (e.g., "course", "organization", "project")
//   - metadata: JSON (flexible extension)
//   - createdAt: datetime
//   - updatedAt: datetime

// Role relationship: Person -[HAS_ROLE]-> Context
//   Properties:
//   - role: string (e.g., "student", "teacher", "admin", "lead")
//   - since: datetime
//   - metadata: JSON

// Event: Audit trail
//   Properties:
//   - id: string (UUID, globally unique)
//   - tenantKey: string
//   - timestamp: datetime
//   - action: string (e.g., "created", "updated", "deleted", "viewed")
//   - actorKey: string (person who triggered)
//   - targetType: string (e.g., "Person", "Context")
//   - targetKey: string
//   - correlationId: string (for tracing)
//   - metadata: JSON

// ============================================================================
// SAMPLE DATA STRUCTURE (not created here, via API)
// ============================================================================

/*
// Example: Create a person
MERGE (t:Tenant {key: 'edu_demo'})
MERGE (p:Person {tenantKey: 'edu_demo', key: 'john_doe'})
SET p.name = 'John Doe',
    p.email = 'john@example.com',
    p.createdAt = coalesce(p.createdAt, datetime()),
    p.updatedAt = datetime()

// Example: Create a context
MERGE (c:Context {tenantKey: 'edu_demo', key: 'math_101'})
SET c.name = 'Mathematics 101',
    c.type = 'course',
    c.createdAt = coalesce(c.createdAt, datetime()),
    c.updatedAt = datetime()

// Example: Link person to context with role
MATCH (p:Person {tenantKey: 'edu_demo', key: 'john_doe'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'math_101'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'student',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime()

// Example: Record event
CREATE (e:Event {
  id: randomUUID(),
  tenantKey: 'edu_demo',
  timestamp: datetime(),
  action: 'enrolled',
  actorKey: 'john_doe',
  targetType: 'Context',
  targetKey: 'math_101',
  correlationId: 'corr-123',
  metadata: '{"source": "whatsapp"}'
})
*/

// ============================================================================
// VERIFICATION
// ============================================================================

// This file defines structure only.
// Actual data is created via:
// 1. seeds (packages/graph/seeds/*)
// 2. API calls (upsert functions)
// 3. Agents/workers

// Verification queries (run after seeds):
// MATCH (t:Tenant) RETURN t.key, t.name
// MATCH (p:Person) RETURN p.tenantKey, p.key, p.name LIMIT 10
// MATCH (c:Context) RETURN c.tenantKey, c.key, c.name, c.type LIMIT 10
// MATCH (p:Person)-[r:HAS_ROLE]->(c:Context) RETURN p.key, r.role, c.key LIMIT 10
// MATCH (e:Event) RETURN e ORDER BY e.timestamp DESC LIMIT 10
