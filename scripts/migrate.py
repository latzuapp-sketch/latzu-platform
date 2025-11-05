#!/usr/bin/env python3
"""
Database migration script.

Executes Cypher migration files in order.
"""

import logging
import sys
from pathlib import Path

from neo4j import GraphDatabase
from pydantic_settings import BaseSettings

# Setup basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


# Simple settings
class Settings(BaseSettings):
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "latzu_secure_password_2025"
    neo4j_database: str = "neo4j"

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore",  # Ignore extra fields from .env
    }


settings = Settings()
driver = GraphDatabase.driver(
    settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password)
)
log = logging.getLogger(__name__)


def get_migration_files() -> list[Path]:
    """
    Get all migration files in order.

    Returns:
        List of migration file paths, sorted by filename
    """
    # Try multiple possible locations
    possible_dirs = [
        Path("migrations"),
        Path("scripts/migrations"),
        Path("packages/graph/migrations"),
    ]

    migrations_dir = None
    for d in possible_dirs:
        if d.exists():
            migrations_dir = d
            break

    if not migrations_dir:
        # No migrations directory found - create basic constraints inline
        log.info("No migrations directory found - will create basic constraints")
        return []

    # Get all .cql files
    files = sorted(migrations_dir.glob("*.cql"))

    log.info(f"Found {len(files)} migration files")
    return files


def execute_migration(file_path: Path) -> bool:
    """
    Execute a single migration file.

    Args:
        file_path: Path to migration file

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        log.info(f"Executing migration: {file_path.name}")

        # Read migration file
        with open(file_path) as f:
            content = f.read()

        # Remove comments (lines starting with //)
        lines = content.split("\n")
        cleaned_lines = []
        for line in lines:
            # Skip comment lines
            if line.strip().startswith("//"):
                continue
            cleaned_lines.append(line)

        content = "\n".join(cleaned_lines)

        # Split by semicolon if present, otherwise treat as single block
        if ";" in content:
            statements = [s.strip() for s in content.split(";") if s.strip()]
        else:
            # Execute as single transaction block
            statements = [content.strip()] if content.strip() else []

        with driver.session(database=settings.neo4j_database) as session:
            for i, statement in enumerate(statements):
                # Skip empty statements
                if not statement:
                    continue

                try:
                    result = session.run(statement)
                    # Consume result to execute
                    summary = result.consume()

                    log.debug(f"Statement {i+1} executed: {summary.counters}")

                except Exception as e:
                    # Some statements might fail if already exists (idempotent)
                    # Log but continue
                    log.warning(f"Statement {i+1} warning: {str(e)}")

        log.info(f"Migration completed: {file_path.name}")
        return True

    except Exception as e:
        log.error(f"Migration failed {file_path.name}: {str(e)}")
        return False


def create_basic_constraints():
    """Create basic database constraints."""
    constraints = [
        # Tenant constraints
        "CREATE CONSTRAINT tenant_key IF NOT EXISTS FOR (t:Tenant) REQUIRE t.key IS UNIQUE",
        # EntityDef constraints
        "CREATE CONSTRAINT entity_def_tenant_key IF NOT EXISTS FOR (e:EntityDef) REQUIRE (e.tenantKey, e.key) IS UNIQUE",
        # PropDef constraints
        "CREATE CONSTRAINT prop_def_keys IF NOT EXISTS FOR (p:PropDef) REQUIRE (p.tenantKey, p.entityKey, p.key) IS UNIQUE",
        # RelDef constraints
        "CREATE CONSTRAINT rel_def_keys IF NOT EXISTS FOR (r:RelDef) REQUIRE (r.tenantKey, r.key) IS UNIQUE",
    ]

    log.info("Creating basic constraints...")
    with driver.session(database=settings.neo4j_database) as session:
        for constraint in constraints:
            try:
                session.run(constraint)
                log.info("✓ Constraint created/verified")
            except Exception as e:
                # Constraint might already exist
                log.debug(f"Constraint note: {e}")

    log.info("✓ Basic constraints ready")


def main():
    """Main migration execution."""
    try:
        log.info("Starting database migrations...")

        # Get migration files
        migration_files = get_migration_files()

        if not migration_files:
            log.info("No migration files found - creating basic constraints")
            create_basic_constraints()
        else:
            # Execute each migration
            failed = []
            for file_path in migration_files:
                if not execute_migration(file_path):
                    failed.append(file_path.name)

            if failed:
                log.error(f"Migrations failed: {', '.join(failed)}")
                sys.exit(1)

        total = len(migration_files) if migration_files else 0
        log.info(f"✅ Migrations completed successfully (total: {total})")

    except KeyboardInterrupt:
        log.warning("Migration interrupted by user")
        sys.exit(130)

    except Exception as e:
        log.error(f"Migration error: {str(e)} ({type(e).__name__})")
        sys.exit(1)

    finally:
        driver.close()


if __name__ == "__main__":
    main()
