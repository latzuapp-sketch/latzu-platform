"""Dynamic relationship service - manage relationships between entities."""

import json
from typing import Any

from core.db import get_driver
from shared.config import get_settings
from shared.utils.datetime import utc_now_str


class DynamicRelationshipService:
    """Service for dynamic relationship operations."""

    def __init__(self):
        self.driver = get_driver()
        self.settings = get_settings()

    async def create_link(
        self,
        tenant_key: str,
        from_entity_key: str,
        from_key: str,
        rel_type: str,
        to_entity_key: str,
        to_key: str,
        properties: dict[str, Any] | None = None,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a relationship between two entities."""
        properties = properties or {}
        user_context = user_context or {}

        # Serialize JSON/dict properties to strings
        serialized_props = {}
        for key, value in properties.items():
            if isinstance(value, (dict, list)):
                serialized_props[key] = json.dumps(value)
            else:
                serialized_props[key] = value

        # Add metadata
        rel_props = {
            **serialized_props,
            "type": rel_type,
            "createdAt": utc_now_str(),
        }

        query = f"""
        MATCH (from {{tenantKey: $tenant_key, entityKey: $from_entity_key, key: $from_key}})
        MATCH (to {{tenantKey: $tenant_key, entityKey: $to_entity_key, key: $to_key}})
        CREATE (from)-[r:{rel_type} $props]->(to)
        RETURN r {{
            .*,
            type: type(r),
            from: {{key: from.key, entityKey: from.entityKey}},
            to: {{key: to.key, entityKey: to.entityKey}}
        }} as relationship
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                from_entity_key=from_entity_key,
                from_key=from_key,
                to_entity_key=to_entity_key,
                to_key=to_key,
                props=rel_props,
            )
            record = result.single()

            if not record:
                raise ValueError("Failed to create relationship")

            return dict(record["relationship"])

    async def get_relationships(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        direction: str = "both",
        rel_type: str | None = None,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Get all relationships for an entity."""
        user_context = user_context or {}

        if direction == "outgoing":
            if rel_type:
                pattern = f"(n)-[r:{rel_type}]->()"
            else:
                pattern = "(n)-[r]->()"
        elif direction == "incoming":
            if rel_type:
                pattern = f"(n)<-[r:{rel_type}]-()"
            else:
                pattern = "(n)<-[r]-()"
        else:
            if rel_type:
                pattern = f"(n)-[r:{rel_type}]-()"
            else:
                pattern = "(n)-[r]-()"

        query = f"""
        MATCH (n {{tenantKey: $tenant_key, entityKey: $entity_key, key: $key}})
        MATCH {pattern}
        RETURN r {{.*, type: type(r)}} as relationship
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

            return [dict(record["relationship"]) for record in result]

    async def remove_link(
        self,
        tenant_key: str,
        from_entity_key: str,
        from_key: str,
        rel_type: str,
        to_entity_key: str,
        to_key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """Remove a relationship between two entities."""
        user_context = user_context or {}
        query = f"""
        MATCH (from {{tenantKey: $tenant_key, entityKey: $from_entity_key, key: $from_key}})
              -[r:{rel_type}]->
              (to {{tenantKey: $tenant_key, entityKey: $to_entity_key, key: $to_key}})
        DELETE r
        RETURN count(r) as deleted
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                from_entity_key=from_entity_key,
                from_key=from_key,
                to_entity_key=to_entity_key,
                to_key=to_key,
            )
            record = result.single()

            return record["deleted"] > 0

    async def get_related_entities(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        rel_type: str,
        direction: str = "outgoing",
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Get entities related to this entity."""
        user_context = user_context or {}
        if direction == "outgoing":
            pattern = f"(n)-[r:{rel_type}]->(related)"
        elif direction == "incoming":
            pattern = f"(n)<-[r:{rel_type}]-(related)"
        else:
            pattern = f"(n)-[r:{rel_type}]-(related)"

        query = f"""
        MATCH (n {{tenantKey: $tenant_key, entityKey: $entity_key, key: $key}})
        MATCH {pattern}
        RETURN related
        """

        with self.driver.session(database=self.settings.neo4j_database) as session:
            result = session.run(
                query,
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

            return [dict(record["related"]) for record in result]


def get_dynamic_relationship_service() -> DynamicRelationshipService:
    """Get dynamic relationship service instance."""
    return DynamicRelationshipService()
