// ============================================================================
// 040_seeds_dev.cql
// Development seed data
// ============================================================================
//
// Purpose:
// - Create demo tenant
// - Sample data for testing
// - Idempotent (safe to run multiple times)
//
// Run: In development only
// ============================================================================

// ============================================================================
// DEMO TENANT: edu_demo
// ============================================================================

MERGE (t:Tenant {key: 'edu_demo'})
SET t.name = 'Education Demo',
    t.description = 'Demo tenant for educational platform',
    t.createdAt = coalesce(t.createdAt, datetime()),
    t.updatedAt = datetime(),
    t.version = coalesce(t.version, 1);

// ============================================================================
// CONTEXTS (Courses/Organizations)
// ============================================================================

MERGE (c1:Context {tenantKey: 'edu_demo', key: 'math_101'})
SET c1.name = 'Mathematics 101',
    c1.type = 'course',
    c1.description = 'Introduction to Calculus',
    c1.metadata = '{"level": "undergraduate", "credits": 3}',
    c1.createdAt = coalesce(c1.createdAt, datetime()),
    c1.updatedAt = datetime();

MERGE (c2:Context {tenantKey: 'edu_demo', key: 'physics_201'})
SET c2.name = 'Physics 201',
    c2.type = 'course',
    c2.description = 'Classical Mechanics',
    c2.metadata = '{"level": "undergraduate", "credits": 4}',
    c2.createdAt = coalesce(c2.createdAt, datetime()),
    c2.updatedAt = datetime();

MERGE (c3:Context {tenantKey: 'edu_demo', key: 'cs_department'})
SET c3.name = 'Computer Science Department',
    c3.type = 'organization',
    c3.description = 'CS academic department',
    c3.metadata = '{"building": "Tech Hall", "floor": 3}',
    c3.createdAt = coalesce(c3.createdAt, datetime()),
    c3.updatedAt = datetime();

// ============================================================================
// PERSONS (Students, Teachers, Admins)
// ============================================================================

// Students
MERGE (p1:Person {tenantKey: 'edu_demo', key: 'alice_smith'})
SET p1.name = 'Alice Smith',
    p1.email = 'alice@example.com',
    p1.phone = '+1234567890',
    p1.metadata = '{"year": 2, "major": "Mathematics"}',
    p1.createdAt = coalesce(p1.createdAt, datetime()),
    p1.updatedAt = datetime();

MERGE (p2:Person {tenantKey: 'edu_demo', key: 'bob_jones'})
SET p2.name = 'Bob Jones',
    p2.email = 'bob@example.com',
    p2.phone = '+1234567891',
    p2.metadata = '{"year": 3, "major": "Physics"}',
    p2.createdAt = coalesce(p2.createdAt, datetime()),
    p2.updatedAt = datetime();

MERGE (p3:Person {tenantKey: 'edu_demo', key: 'carol_williams'})
SET p3.name = 'Carol Williams',
    p3.email = 'carol@example.com',
    p3.metadata = '{"year": 1, "major": "Computer Science"}',
    p3.createdAt = coalesce(p3.createdAt, datetime()),
    p3.updatedAt = datetime();

// Teachers
MERGE (p4:Person {tenantKey: 'edu_demo', key: 'prof_martinez'})
SET p4.name = 'Dr. Maria Martinez',
    p4.email = 'maria.martinez@university.edu',
    p4.phone = '+1234567892',
    p4.metadata = '{"title": "Professor", "department": "Mathematics"}',
    p4.createdAt = coalesce(p4.createdAt, datetime()),
    p4.updatedAt = datetime();

MERGE (p5:Person {tenantKey: 'edu_demo', key: 'prof_johnson'})
SET p5.name = 'Dr. Robert Johnson',
    p5.email = 'r.johnson@university.edu',
    p5.metadata = '{"title": "Associate Professor", "department": "Physics"}',
    p5.createdAt = coalesce(p5.createdAt, datetime()),
    p5.updatedAt = datetime();

// Admin
MERGE (p6:Person {tenantKey: 'edu_demo', key: 'admin_user'})
SET p6.name = 'System Admin',
    p6.email = 'admin@university.edu',
    p6.metadata = '{"role": "administrator"}',
    p6.createdAt = coalesce(p6.createdAt, datetime()),
    p6.updatedAt = datetime();

// ============================================================================
// RELATIONSHIPS (Roles)
// ============================================================================

// Alice: Student in Math 101
MATCH (p:Person {tenantKey: 'edu_demo', key: 'alice_smith'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'math_101'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'student',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime();

// Bob: Student in Physics 201
MATCH (p:Person {tenantKey: 'edu_demo', key: 'bob_jones'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'physics_201'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'student',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime();

// Carol: Student in both courses
MATCH (p:Person {tenantKey: 'edu_demo', key: 'carol_williams'})
MATCH (c1:Context {tenantKey: 'edu_demo', key: 'math_101'})
MATCH (c2:Context {tenantKey: 'edu_demo', key: 'physics_201'})
MERGE (p)-[r1:HAS_ROLE]->(c1)
SET r1.role = 'student',
    r1.since = coalesce(r1.since, datetime())
MERGE (p)-[r2:HAS_ROLE]->(c2)
SET r2.role = 'student',
    r2.since = coalesce(r2.since, datetime());

// Prof Martinez: Teacher of Math 101
MATCH (p:Person {tenantKey: 'edu_demo', key: 'prof_martinez'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'math_101'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'teacher',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime();

// Prof Johnson: Teacher of Physics 201
MATCH (p:Person {tenantKey: 'edu_demo', key: 'prof_johnson'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'physics_201'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'teacher',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime();

// Admin: Admin of CS Department
MATCH (p:Person {tenantKey: 'edu_demo', key: 'admin_user'})
MATCH (c:Context {tenantKey: 'edu_demo', key: 'cs_department'})
MERGE (p)-[r:HAS_ROLE]->(c)
SET r.role = 'admin',
    r.since = coalesce(r.since, datetime()),
    r.updatedAt = datetime();

// ============================================================================
// SAMPLE EVENTS
// ============================================================================

// Event: Alice enrolled in Math 101
CREATE (e1:Event {
  id: randomUUID(),
  tenantKey: 'edu_demo',
  timestamp: datetime(),
  action: 'enrolled',
  actorKey: 'alice_smith',
  targetType: 'Context',
  targetKey: 'math_101',
  correlationId: 'seed-001',
  metadata: '{"source": "admin", "method": "manual"}'
});

// Event: Bob enrolled in Physics 201
CREATE (e2:Event {
  id: randomUUID(),
  tenantKey: 'edu_demo',
  timestamp: datetime(),
  action: 'enrolled',
  actorKey: 'bob_jones',
  targetType: 'Context',
  targetKey: 'physics_201',
  correlationId: 'seed-002',
  metadata: '{"source": "whatsapp", "method": "self-service"}'
});

// ============================================================================
// VERIFICATION
// ============================================================================

// Count nodes by type
MATCH (t:Tenant {key: 'edu_demo'})
WITH t
MATCH (p:Person {tenantKey: t.key})
WITH t, count(p) as person_count
MATCH (c:Context {tenantKey: t.key})
WITH t, person_count, count(c) as context_count
MATCH (e:Event {tenantKey: t.key})
RETURN
  t.key as tenant,
  person_count,
  context_count,
  count(e) as event_count;

// Show enrollments
MATCH (p:Person)-[r:HAS_ROLE]->(c:Context)
WHERE p.tenantKey = 'edu_demo'
RETURN p.name as person, r.role as role, c.name as context
ORDER BY p.name, c.name;
