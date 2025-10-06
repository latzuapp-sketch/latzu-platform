// ============================================================================
// 000_bootstrap.cql
// Bootstrap configuration for Latzu Platform
// ============================================================================
//
// Purpose:
// - Initialize database
// - Verify APOC availability
// - Set initial configurations
//
// Run: First migration, idempotent
// ============================================================================

// Check Neo4j version (should be 5.x)
CALL dbms.components() YIELD name, versions, edition
WHERE name = 'Neo4j Kernel'
RETURN versions[0] as version, edition;

// Verify APOC is available (if installed)
CALL dbms.procedures() YIELD name
WHERE name STARTS WITH 'apoc'
RETURN count(*) as apoc_procedures;

// Show current database
CALL db.info() YIELD name
RETURN name as current_database;
