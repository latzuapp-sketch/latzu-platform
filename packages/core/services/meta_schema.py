"""
Meta-Schema Service - Lee el meta-modelo desde Neo4j
"""

from typing import Any

from packages.core.db import get_session
from packages.shared.logging import get_logger

log = get_logger(__name__)


class MetaSchemaService:
    """
    Servicio que lee el meta-modelo desde Neo4j.
    Este es el corazón del sistema data-driven.
    """

    def get_entity_schema(self, tenant_key: str, entity_key: str) -> dict[str, Any] | None:
        """
        Lee el schema completo de una entidad desde Neo4j.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity identifier (ej: 'assignment', 'student')

        Returns:
            Dict con entity, properties, relationships, policies
            None si no existe

        Example:
            schema = meta_schema.get_entity_schema('edu_demo', 'assignment')
            # {
            #   'entity': {'key': 'assignment', 'label': 'Assignment', ...},
            #   'properties': [{...}, {...}],
            #   'relationships': [{...}],
            #   'policies': [{...}]
            # }
        """
        query = """
        MATCH (t:Tenant {key: $tenant_key})-[:DEFINES]->(e:EntityDef {key: $entity_key})

        // Obtener todas las propiedades
        OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)

        // Obtener relaciones donde esta entidad participa
        OPTIONAL MATCH (t)-[:DEFINES]->(r:RelDef)
        WHERE r.fromEntity = $entity_key OR r.toEntity = $entity_key

        // Obtener políticas de acceso
        OPTIONAL MATCH (e)-[:POLICY]->(pol:Policy)

        RETURN
            e as entity,
            collect(DISTINCT p) as properties,
            collect(DISTINCT r) as relationships,
            collect(DISTINCT pol) as policies
        """

        with get_session() as session:
            result = session.run(query, tenant_key=tenant_key, entity_key=entity_key)

            record = result.single()

            if not record or not record["entity"]:
                log.warning(
                    "entity_schema_not_found",
                    tenant_key=tenant_key,
                    entity_key=entity_key,
                )
                return None

            schema = {
                "entity": dict(record["entity"]),
                "properties": [dict(p) for p in record["properties"] if p is not None],
                "relationships": [dict(r) for r in record["relationships"] if r is not None],
                "policies": [dict(pol) for pol in record["policies"] if pol is not None],
            }

            log.debug(
                "entity_schema_loaded",
                tenant_key=tenant_key,
                entity_key=entity_key,
                properties_count=len(schema["properties"]),
                relationships_count=len(schema["relationships"]),
            )

            return schema

    def list_entities(self, tenant_key: str) -> list[dict[str, Any]]:
        """
        Lista todas las entidades definidas para un tenant.

        Args:
            tenant_key: Tenant identifier

        Returns:
            Lista de EntityDef
        """
        query = """
        MATCH (t:Tenant {key: $tenant_key})-[:DEFINES]->(e:EntityDef)
        OPTIONAL MATCH (e)-[:HAS_PROP]->(p:PropDef)
        RETURN
            e as entity,
            count(p) as properties_count
        ORDER BY e.label
        """

        with get_session() as session:
            result = session.run(query, tenant_key=tenant_key)

            entities = []
            for record in result:
                entity = dict(record["entity"])
                entity["properties_count"] = record["properties_count"]
                entities.append(entity)

            log.debug("entities_listed", tenant_key=tenant_key, count=len(entities))

            return entities

    def get_entity_label(self, tenant_key: str, entity_key: str) -> str:
        """
        Obtiene el label de Neo4j para una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity key

        Returns:
            Label string (ej: 'Assignment', 'Student')
        """
        schema = self.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValueError(f"Entity '{entity_key}' not found")

        return schema["entity"]["label"]

    def validate_entity_exists(self, tenant_key: str, entity_key: str) -> bool:
        """
        Verifica si una entidad existe en el meta-modelo.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity key

        Returns:
            True si existe, False si no
        """
        query = """
        MATCH (t:Tenant {key: $tenant_key})-[:DEFINES]->(e:EntityDef {key: $entity_key})
        RETURN count(e) > 0 as exists
        """

        with get_session() as session:
            result = session.run(query, tenant_key=tenant_key, entity_key=entity_key)
            record = result.single()
            return record["exists"] if record else False


# Singleton instance
_meta_schema_service = None


def get_meta_schema_service() -> MetaSchemaService:
    """Get singleton instance of MetaSchemaService."""
    global _meta_schema_service
    if _meta_schema_service is None:
        _meta_schema_service = MetaSchemaService()
    return _meta_schema_service
