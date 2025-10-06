// ============================================================================
// 020_meta_model.cql
// Create meta-model base structure
// ============================================================================
//
// Purpose:
// - Define meta-model nodes and relationships
// - Allow dynamic schema evolution
// - Support multi-tenancy
//
// Run: After constraints, idempotent
// ============================================================================

// Note: This file defines the STRUCTURE of the meta-model.
// Actual tenant-specific meta-models are created via API.

// ============================================================================
// GLOBAL META-MODEL DOCUMENTATION
// ============================================================================

// The meta-model enables "Domain-as-Data":
//
// Tenant → DEFINES → EntityDef → HAS_PROP → PropDef
//                             → HAS_REL  → RelDef
//                             → POLICY   → Policy
//
// EntityDef: Defines a node type (e.g., "Lead", "Student", "Course")
//   - key: "lead", "student", "course"
//   - label: "Lead", "Student", "Course"
//   - description: Human-readable description
//
// PropDef: Defines a property of an entity
//   - key: "email", "score", "status"
//   - type: "string", "integer", "float", "boolean", "date", "datetime"
//   - required: boolean
//   - default: optional default value
//
// RelDef: Defines a relationship type
//   - key: "ENROLLED_IN", "ASSIGNED_TO"
//   - fromEntity: "student"
//   - toEntity: "course"
//   - cardinality: "one-to-one", "one-to-many", "many-to-many"
//
// Policy: Defines access control
//   - key: "can_read", "can_write", "can_admin"
//   - expression: Safe expression (no eval)
//   - scope: "entity", "property", "relationship"

// ============================================================================
// EXAMPLE: How a tenant's meta-model looks (created via API)
// ============================================================================

// This is an EXAMPLE, not executed here:
/*
// Create tenant
MERGE (t:Tenant {key: 'edu_demo'})
SET t.name = 'Education Demo',
    t.createdAt = datetime(),
    t.version = 1

// Define "Student" entity
CREATE (t)-[:DEFINES]->(e:EntityDef {
  tenantKey: 'edu_demo',
  key: 'student',
  label: 'Student',
  description: 'Student in the system',
  createdAt: datetime()
})

// Define properties for "Student"
CREATE (e)-[:HAS_PROP]->(p1:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'student',
  key: 'email',
  type: 'string',
  required: true,
  createdAt: datetime()
})

CREATE (e)-[:HAS_PROP]->(p2:PropDef {
  tenantKey: 'edu_demo',
  entityKey: 'student',
  key: 'grade',
  type: 'integer',
  required: false,
  createdAt: datetime()
})

// Define "Course" entity
CREATE (t)-[:DEFINES]->(e2:EntityDef {
  tenantKey: 'edu_demo',
  key: 'course',
  label: 'Course',
  description: 'Educational course',
  createdAt: datetime()
})

// Define relationship
CREATE (t)-[:DEFINES]->(r:RelDef {
  tenantKey: 'edu_demo',
  key: 'ENROLLED_IN',
  fromEntity: 'student',
  toEntity: 'course',
  cardinality: 'many-to-many',
  createdAt: datetime()
})

// Define policy
CREATE (e)-[:POLICY]->(pol:Policy {
  tenantKey: 'edu_demo',
  key: 'student_read',
  expression: 'role == "teacher" OR role == "admin"',
  scope: 'entity',
  createdAt: datetime()
})
*/

// ============================================================================
// VERIFICATION QUERIES (for documentation)
// ============================================================================

// Query to get all entity definitions for a tenant:
// MATCH (t:Tenant {key: $tenantKey})-[:DEFINES]->(e:EntityDef)
// OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)
// OPTIONAL MATCH (e)-[:POLICY]->(pol:Policy)
// RETURN t, e, collect(p) as properties, collect(pol) as policies

// Query to get relationship definitions:
// MATCH (t:Tenant {key: $tenantKey})-[:DEFINES]->(r:RelDef)
// RETURN r

// This file is intentionally minimal - the meta-model is created dynamically!
