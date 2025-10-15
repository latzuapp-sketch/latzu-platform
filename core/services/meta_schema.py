"""Meta schema service - manage entity definitions."""

import json
from typing import Any

from core.db import get_driver
from shared.config import get_settings


class MetaSchemaService:
    """Service for meta schema operations."""

    def __init__(self):
        self.driver = get_driver()
        self.settings = get_settings()

    async def get_entity_def(self, tenant_key: str, entity_key: str) -> dict[str, Any] | None:
        """Get entity definition with properties."""
        query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)
        RETURN e, collect(p) as properties
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
            )
            record = result.single()

            if not record or not record["e"]:
                return None

            entity_def = dict(record["e"])
            properties = [dict(p) for p in record["properties"] if p]

            # Parse JSON fields
            for key in ["listView", "permissions"]:
                if key in entity_def and isinstance(entity_def[key], str):
                    entity_def[key] = json.loads(entity_def[key])

            for prop in properties:
                for key in ["validations", "ui"]:
                    if key in prop and isinstance(prop[key], str):
                        prop[key] = json.loads(prop[key])

            return {
                "entity": entity_def,
                "properties": properties,
            }

    def get_entity_schema(self, tenant_key: str, entity_key: str) -> dict[str, Any] | None:
        """Get entity schema (sync wrapper for backward compatibility)."""
        import asyncio

        return asyncio.run(self.get_entity_def(tenant_key, entity_key))

    async def list_entity_defs(self, tenant_key: str) -> list[dict[str, Any]]:
        """List all entity definitions for tenant."""
        query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key})
        RETURN e
        ORDER BY e.label
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(query, tenant_key=tenant_key)

            entities = []
            for record in result:
                entity_def = dict(record["e"])

                # Parse JSON fields
                for key in ["listView", "permissions"]:
                    if key in entity_def and isinstance(entity_def[key], str):
                        entity_def[key] = json.loads(entity_def[key])

                entities.append(entity_def)

            return entities

    def list_entities(self, tenant_key: str) -> list[dict[str, Any]]:
        """List entities (sync wrapper for backward compatibility)."""
        import asyncio

        return asyncio.run(self.list_entity_defs(tenant_key))

    async def create_entity_def(
        self, tenant_key: str, entity_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create entity definition."""
        query = """
        MATCH (t:Tenant {key: $tenant_key})
        CREATE (t)-[:DEFINES]->(e:EntityDef {
            tenantKey: $tenant_key,
            key: $entity_key,
            label: $label,
            icon: $icon,
            createdAt: datetime()
        })
        RETURN e
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_data["key"],
                label=entity_data["label"],
                icon=entity_data.get("icon", "📦"),
            )
            record = result.single()

            return dict(record["e"])


def get_meta_schema_service() -> MetaSchemaService:
    """Get meta schema service instance."""
    return MetaSchemaService()
