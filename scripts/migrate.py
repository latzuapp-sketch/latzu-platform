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


# Simple settings
class Settings(BaseSettings):
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "latzu_secure_password_2025"
    neo4j_database: str = "neo4j"

    class Config:
        env_file = ".env"
        case_sensitive = False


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
    migrations_dir = Path("packages/graph/migrations")

    if not migrations_dir.exists():
        log.error("migrations_directory_not_found", path=str(migrations_dir))
        return []

    # Get all .cql files
    files = sorted(migrations_dir.glob("*.cql"))

    log.info("migrations_found", count=len(files))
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
        log.info("migration_executing", file=file_path.name)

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

                    log.debug(
                        "statement_executed",
                        file=file_path.name,
                        statement_num=i + 1,
                        counters=summary.counters,
                    )

                except Exception as e:
                    # Some statements might fail if already exists (idempotent)
                    # Log but continue
                    log.warning(
                        "statement_warning",
                        file=file_path.name,
                        statement_num=i + 1,
                        error=str(e),
                    )

        log.info("migration_completed", file=file_path.name)
        return True

    except Exception as e:
        log.error(
            "migration_failed",
            file=file_path.name,
            error=str(e),
            error_type=type(e).__name__,
        )
        return False


def main():
    """Main migration execution."""
    try:
        log.info("migration_starting")

        # Get migration files
        migration_files = get_migration_files()

        if not migration_files:
            log.error("no_migrations_found")
            sys.exit(1)

        # Execute each migration
        failed = []
        for file_path in migration_files:
            if not execute_migration(file_path):
                failed.append(file_path.name)

        if failed:
            log.error("migrations_failed", failed_files=failed)
            sys.exit(1)

        log.info(
            "migrations_completed_successfully",
            total=len(migration_files),
        )

    except KeyboardInterrupt:
        log.warning("migration_interrupted")
        sys.exit(130)

    except Exception as e:
        log.error(
            "migration_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        sys.exit(1)

    finally:
        driver.close()


if __name__ == "__main__":
    main()
