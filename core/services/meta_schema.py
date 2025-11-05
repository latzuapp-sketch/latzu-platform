"""Meta schema service - manage entity definitions."""

import json
from typing import Any

from core.db import get_driver
from shared.config import get_settings


def _serialize_neo4j_types(obj: Any) -> Any:
    """Convert Neo4j types to JSON-serializable types."""
    if obj is None:
        return None

    # Handle Neo4j DateTime
    if hasattr(obj, "to_native"):
        # Neo4j DateTime has to_native() method
        return obj.to_native().isoformat()

    # Handle dict
    if isinstance(obj, dict):
        return {k: _serialize_neo4j_types(v) for k, v in obj.items()}

    # Handle list
    if isinstance(obj, list):
        return [_serialize_neo4j_types(item) for item in obj]

    return obj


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

            # Serialize Neo4j types
            entity_def = _serialize_neo4j_types(entity_def)
            properties = [_serialize_neo4j_types(p) for p in properties]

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

                # Serialize Neo4j types
                entity_def = _serialize_neo4j_types(entity_def)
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

    async def create_full_entity_def(
        self, tenant_key: str, entity_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create complete entity definition with properties."""

        # First ensure tenant exists
        with self.driver.session(database=self.settings.neo4j_database) as session:
            session.run(
                """
                MERGE (t:Tenant {key: $tenant_key})
                ON CREATE SET t.name = $tenant_key, t.createdAt = datetime()
                """,
                tenant_key=tenant_key,
            )

        # Create EntityDef
        query = """
        MATCH (t:Tenant {key: $tenant_key})
        MERGE (t)-[:DEFINES]->(e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        SET e.label = $label,
            e.labelPlural = $label_plural,
            e.icon = $icon,
            e.color = $color,
            e.description = $description,
            e.listView = $list_view,
            e.permissions = $permissions,
            e.createdAt = coalesce(e.createdAt, datetime()),
            e.updatedAt = datetime()
        RETURN e
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_data["key"],
                label=entity_data["label"],
                label_plural=entity_data.get("labelPlural", entity_data["label"] + "s"),
                icon=entity_data.get("icon", "📦"),
                color=entity_data.get("color", "#3B82F6"),
                description=entity_data.get("description", ""),
                list_view=json.dumps(entity_data.get("listView", {})),
                permissions=json.dumps(entity_data.get("permissions", {})),
            )
            entity_def = dict(result.single()["e"])

            # Delete existing properties (for clean update)
            session.run(
                """
                MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})-[r:HAS_PROP]->(p:PropDef)
                DELETE r, p
                """,
                tenant_key=tenant_key,
                entity_key=entity_data["key"],
            )

            # Create properties
            properties = []
            for prop in entity_data.get("properties", []):
                prop_query = """
                MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
                CREATE (e)-[:HAS_PROP]->(p:PropDef {
                    tenantKey: $tenant_key,
                    entityKey: $entity_key,
                    key: $prop_key,
                    type: $type,
                    required: $required,
                    defaultValue: $default_value,
                    validations: $validations,
                    ui: $ui,
                    createdAt: datetime()
                })
                RETURN p
                """

                result = session.run(
                    prop_query,
                    tenant_key=tenant_key,
                    entity_key=entity_data["key"],
                    prop_key=prop["key"],
                    type=prop["type"],
                    required=prop.get("required", False),
                    default_value=(
                        json.dumps(prop["defaultValue"]) if "defaultValue" in prop else None
                    ),
                    validations=json.dumps(prop.get("validations", {})),
                    ui=json.dumps(prop.get("ui", {})),
                )

                prop_def = dict(result.single()["p"])
                properties.append(prop_def)

        # Serialize Neo4j types (DateTime objects) to strings
        entity_def = _serialize_neo4j_types(entity_def)
        properties = [_serialize_neo4j_types(p) for p in properties]

        return {
            "entity": entity_def,
            "properties": properties,
            "message": f"Entity '{entity_data['key']}' created successfully with {len(properties)} properties",
        }


def get_meta_schema_service() -> MetaSchemaService:
    """Get meta schema service instance."""
    return MetaSchemaService()
