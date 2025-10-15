"""Dynamic entity service - data-driven CRUD for any entity."""

import json
import re
from typing import Any

from core.db import get_driver
from core.db.exceptions import ValidationError
from shared.config import get_settings
from shared.utils.datetime import utc_now_str


class DynamicEntityService:
    """Service for dynamic entity operations."""

    def __init__(self):
        self.driver = get_driver()
        self.settings = get_settings()

    def _validate_data(
        self,
        data: dict[str, Any],
        entity_def: dict[str, Any],
        properties: list[dict[str, Any]],
    ) -> None:
        """Validate data against entity definition."""
        # Check required fields
        for prop in properties:
            prop_key = prop["key"]
            if prop.get("required") and prop_key not in data:
                raise ValidationError(f"Property '{prop_key}' is required")

            # Skip if not present and not required
            if prop_key not in data:
                continue

            value = data[prop_key]
            prop_type = prop.get("type", "string")

            # Type validation
            if prop_type == "string" and not isinstance(value, str):
                raise ValidationError(f"Property '{prop_key}' must be a string")
            elif prop_type == "integer" and not isinstance(value, int):
                raise ValidationError(f"Property '{prop_key}' must be an integer")
            elif prop_type == "number" and not isinstance(value, (int, float)):
                raise ValidationError(f"Property '{prop_key}' must be a number")
            elif prop_type == "boolean" and not isinstance(value, bool):
                raise ValidationError(f"Property '{prop_key}' must be a boolean")

            # Pattern validation
            validations = prop.get("validations", {})
            if isinstance(validations, str):
                validations = json.loads(validations)

            if "pattern" in validations and isinstance(value, str):
                pattern = validations["pattern"]
                if not re.match(pattern, value):
                    raise ValidationError(f"Property '{prop_key}' does not match required format")

    async def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Create a new entity."""
        # Get entity definition and validate
        query_schema = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)
        RETURN e, collect(p) as properties
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query_schema,
                tenant_key=tenant_key,
                entity_key=entity_key,
            )
            record = result.single()

            if not record or not record["e"]:
                raise ValueError(f"Entity definition not found: {entity_key}")

            entity_def = dict(record["e"])
            properties = [dict(p) for p in record["properties"] if p]

            # Validate data
            self._validate_data(data, entity_def, properties)

            # Serialize JSON/dict properties to strings
            serialized_data = {}
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    serialized_data[key] = json.dumps(value)
                else:
                    serialized_data[key] = value

            # Add metadata
            data_with_meta = {
                **serialized_data,
                "tenantKey": tenant_key,
                "entityKey": entity_key,
                "createdAt": utc_now_str(),
                "updatedAt": utc_now_str(),
            }

            # Create node
            label = entity_def.get("label", entity_key.capitalize())
            create_query = f"""
            CREATE (n:{label} $props)
            RETURN n
            """

            result = session.run(create_query, props=data_with_meta)
            record = result.single()

            return self._deserialize_entity(dict(record["n"]))

    def _deserialize_entity(self, entity: dict[str, Any]) -> dict[str, Any]:
        """Deserialize JSON strings back to dicts/lists."""
        result = {}
        for key, value in entity.items():
            if isinstance(value, str) and value.startswith(("{", "[")):
                try:
                    result[key] = json.loads(value)
                except (json.JSONDecodeError, ValueError):
                    result[key] = value
            else:
                result[key] = value
        return result

    async def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any],
    ) -> dict[str, Any] | None:
        """Get an entity by key."""
        query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        MATCH (n {tenantKey: $tenant_key, entityKey: $entity_key, key: $key})
        WHERE labels(n)[0] = e.label
        RETURN n
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )
            record = result.single()

            if not record:
                return None

            return self._deserialize_entity(dict(record["n"]))

    async def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """List entities with filters."""
        query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        MATCH (n {tenantKey: $tenant_key, entityKey: $entity_key})
        WHERE labels(n)[0] = e.label
        RETURN n
        ORDER BY n.createdAt DESC
        SKIP $offset
        LIMIT $limit
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                offset=offset,
                limit=limit,
            )

            return [self._deserialize_entity(dict(record["n"])) for record in result]

    async def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any],
    ) -> dict[str, Any]:
        """Update an entity."""
        # Get entity definition
        query_schema = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)
        RETURN e, collect(p) as properties
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query_schema,
                tenant_key=tenant_key,
                entity_key=entity_key,
            )
            record = result.single()

            if not record or not record["e"]:
                raise ValueError(f"Entity definition not found: {entity_key}")

            entity_def = dict(record["e"])
            properties = [dict(p) for p in record["properties"] if p]

            # Validate data (partial update, so required check is skipped)
            for prop in properties:
                prop_key = prop["key"]
                if prop_key in data:
                    value = data[prop_key]
                    prop_type = prop.get("type", "string")

                    # Type validation
                    if prop_type == "string" and not isinstance(value, str):
                        raise ValidationError(f"Property '{prop_key}' must be a string")

            # Serialize JSON/dict properties to strings
            serialized_data = {}
            for key_name, value in data.items():
                if isinstance(value, (dict, list)):
                    serialized_data[key_name] = json.dumps(value)
                else:
                    serialized_data[key_name] = value

            # Update node
            data_with_meta = {
                **serialized_data,
                "updatedAt": utc_now_str(),
            }

            label = entity_def.get("label", entity_key.capitalize())
            update_query = f"""
            MATCH (n:{label} {{tenantKey: $tenant_key, entityKey: $entity_key, key: $entity_key_value}})
            SET n += $props
            RETURN n
            """

            result = session.run(
                update_query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                entity_key_value=key,
                props=data_with_meta,
            )
            record = result.single()

            if not record:
                raise ValueError(f"Entity not found: {key}")

            return self._deserialize_entity(dict(record["n"]))

    async def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any],
    ) -> bool:
        """Delete an entity."""
        query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        MATCH (n {tenantKey: $tenant_key, entityKey: $entity_key, key: $key})
        WHERE labels(n)[0] = e.label
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )
            record = result.single()

            return record["deleted"] > 0


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get dynamic entity service instance."""
    return DynamicEntityService()
