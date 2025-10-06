"""
Dynamic Relationship Service - Gestión de relaciones data-driven.

Este servicio permite crear, eliminar y consultar relaciones entre entidades
de forma completamente dinámica, leyendo la definición desde Neo4j.
"""

from typing import Any, Optional

from packages.core.db import get_session
from packages.core.db.exceptions import ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicRelationshipService:
    """
    Servicio para gestionar relaciones entre entidades de forma dinámica.

    Lee el meta-modelo (EntityDef, RelDef) desde Neo4j para validar
    y crear relaciones entre nodos.

    Conceptos clave:
    - Todas las relaciones son validadas contra el meta-modelo
    - Soporta propiedades en las relaciones
    - Multi-tenant por diseño
    - Logging estructurado de todas las operaciones
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create_link(
        self,
        tenant_key: str,
        from_entity_key: str,
        from_key: str,
        rel_type: str,
        to_entity_key: str,
        to_key: str,
        properties: Optional[dict[str, Any]] = None,
        user_context: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """
        Crea una relación entre dos entidades.

        Args:
            tenant_key: Tenant identifier
            from_entity_key: Tipo de entidad origen (ej: "person")
            from_key: Key de la entidad origen
            rel_type: Tipo de relación (ej: "HAS_ROLE", "OWNS", "MEMBER_OF")
            to_entity_key: Tipo de entidad destino (ej: "context")
            to_key: Key de la entidad destino
            properties: Propiedades adicionales de la relación (ej: {"role": "teacher"})
            user_context: Contexto del usuario (para permisos futuros)

        Returns:
            Dict con la relación creada incluyendo nodos conectados

        Raises:
            ValidationError: Si las entidades no existen o la relación es inválida

        Example:
            >>> service = get_dynamic_relationship_service()
            >>> link = service.create_link(
            ...     tenant_key="edu_demo",
            ...     from_entity_key="person",
            ...     from_key="alice",
            ...     rel_type="HAS_ROLE",
            ...     to_entity_key="context",
            ...     to_key="math_101",
            ...     properties={"role": "teacher", "since": "2025-01-01"}
            ... )
        """
        # 1. Validar que las entidades existen en el meta-modelo
        from_schema = self.meta_schema.get_entity_schema(tenant_key, from_entity_key)
        to_schema = self.meta_schema.get_entity_schema(tenant_key, to_entity_key)

        if not from_schema:
            raise ValidationError(f"Entity type '{from_entity_key}' not defined")
        if not to_schema:
            raise ValidationError(f"Entity type '{to_entity_key}' not defined")

        from_label = from_schema["entity"]["label"]
        to_label = to_schema["entity"]["label"]

        # 2. (Opcional) Validar contra RelDef si existe
        # TODO: Implementar validación de RelDef cuando se cree la estructura
        # Por ahora, cualquier relación es permitida

        # 3. Construir query Cypher dinámicamente
        cypher = f"""
        MATCH (from:{from_label} {{tenantKey: $tenantKey, key: $fromKey}})
        MATCH (to:{to_label} {{tenantKey: $tenantKey, key: $toKey}})
        CREATE (from)-[r:{rel_type}]->(to)
        SET r.createdAt = $createdAt,
            r.tenantKey = $tenantKey
        """

        params = {
            "tenantKey": tenant_key,
            "fromKey": from_key,
            "toKey": to_key,
            "createdAt": now_utc(),
        }

        # Agregar propiedades adicionales dinámicamente
        if properties:
            for key, value in properties.items():
                cypher += f",\n            r.{key} = ${key}"
                params[key] = value

        cypher += "\nRETURN r, from, to"

        # 4. Ejecutar en Neo4j
        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()

            if not record:
                raise ValidationError(
                    f"Could not create link: one or both nodes not found "
                    f"({from_entity_key}:{from_key} -> {to_entity_key}:{to_key})"
                )

            # Construir respuesta
            rel_data = dict(record["r"])
            rel_data["type"] = rel_type
            rel_data["from"] = dict(record["from"])
            rel_data["to"] = dict(record["to"])

        log.info(
            "relationship_created",
            tenant_key=tenant_key,
            rel_type=rel_type,
            from_entity=from_entity_key,
            from_key=from_key,
            to_entity=to_entity_key,
            to_key=to_key,
        )

        return rel_data

    def remove_link(
        self,
        tenant_key: str,
        from_entity_key: str,
        from_key: str,
        rel_type: str,
        to_entity_key: str,
        to_key: str,
        user_context: Optional[dict[str, Any]] = None,
    ) -> bool:
        """
        Elimina una relación específica entre dos entidades.

        Args:
            tenant_key: Tenant identifier
            from_entity_key: Tipo de entidad origen
            from_key: Key de la entidad origen
            rel_type: Tipo de relación a eliminar
            to_entity_key: Tipo de entidad destino
            to_key: Key de la entidad destino
            user_context: Contexto del usuario

        Returns:
            True si se eliminó la relación, False si no existía

        Example:
            >>> service = get_dynamic_relationship_service()
            >>> deleted = service.remove_link(
            ...     tenant_key="edu_demo",
            ...     from_entity_key="person",
            ...     from_key="alice",
            ...     rel_type="HAS_ROLE",
            ...     to_entity_key="context",
            ...     to_key="math_101"
            ... )
        """
        # Validar schemas
        from_schema = self.meta_schema.get_entity_schema(tenant_key, from_entity_key)
        to_schema = self.meta_schema.get_entity_schema(tenant_key, to_entity_key)

        if not from_schema or not to_schema:
            return False

        from_label = from_schema["entity"]["label"]
        to_label = to_schema["entity"]["label"]

        # Construir query
        cypher = f"""
        MATCH (from:{from_label} {{tenantKey: $tenantKey, key: $fromKey}})
              -[r:{rel_type}]->
              (to:{to_label} {{tenantKey: $tenantKey, key: $toKey}})
        DELETE r
        RETURN count(r) as deleted
        """

        with get_session() as session:
            result = session.run(
                cypher,
                tenantKey=tenant_key,
                fromKey=from_key,
                toKey=to_key,
            )
            record = result.single()
            deleted = record["deleted"] > 0 if record else False

        if deleted:
            log.info(
                "relationship_deleted",
                tenant_key=tenant_key,
                rel_type=rel_type,
                from_entity=from_entity_key,
                from_key=from_key,
                to_entity=to_entity_key,
                to_key=to_key,
            )
        else:
            log.debug(
                "relationship_not_found",
                tenant_key=tenant_key,
                rel_type=rel_type,
            )

        return deleted

    def get_relationships(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        direction: str = "both",
        rel_type: Optional[str] = None,
        user_context: Optional[dict[str, Any]] = None,
    ) -> list[dict[str, Any]]:
        """
        Obtiene todas las relaciones de una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Tipo de entidad
            key: Key de la entidad
            direction: Dirección de las relaciones
                - "outgoing": Solo relaciones salientes (n)-[r]->(other)
                - "incoming": Solo relaciones entrantes (other)-[r]->(n)
                - "both": Ambas direcciones (n)-[r]-(other)
            rel_type: Filtrar por tipo de relación específico (opcional)
            user_context: Contexto del usuario

        Returns:
            Lista de relaciones, cada una con:
            - type: Tipo de relación
            - properties: Propiedades de la relación
            - direction: "outgoing" o "incoming"
            - other: El otro nodo conectado

        Example:
            >>> service = get_dynamic_relationship_service()
            >>> rels = service.get_relationships(
            ...     tenant_key="edu_demo",
            ...     entity_key="person",
            ...     key="alice",
            ...     direction="both"
            ... )
            >>> # [
            >>> #   {
            >>> #     "type": "HAS_ROLE",
            >>> #     "direction": "outgoing",
            >>> #     "role": "teacher",
            >>> #     "other": {"key": "math_101", "name": "Math 101", ...}
            >>> #   },
            >>> #   ...
            >>> # ]
        """
        # Validar schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            log.warning(
                "get_relationships_entity_not_found",
                tenant_key=tenant_key,
                entity_key=entity_key,
            )
            return []

        label = schema["entity"]["label"]

        # Construir pattern según dirección
        if direction == "outgoing":
            pattern = f"(n:{label})-[r]->(other)"
            rel_direction = "outgoing"
        elif direction == "incoming":
            pattern = f"(other)-[r]->(n:{label})"
            rel_direction = "incoming"
        else:  # both
            # Para "both", hacemos dos queries separadas para saber la dirección
            outgoing = self.get_relationships(
                tenant_key, entity_key, key, "outgoing", rel_type, user_context
            )
            incoming = self.get_relationships(
                tenant_key, entity_key, key, "incoming", rel_type, user_context
            )
            return outgoing + incoming

        # Filtrar por tipo si se especifica
        if rel_type:
            pattern = pattern.replace("[r]", f"[r:{rel_type}]")

        cypher = f"""
        MATCH {pattern}
        WHERE n.tenantKey = $tenantKey AND n.key = $key
        RETURN r, other, type(r) as relType
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)

            relationships = []
            for record in result:
                rel = dict(record["r"])
                rel["type"] = record["relType"]
                rel["direction"] = rel_direction
                rel["other"] = dict(record["other"])
                relationships.append(rel)

        log.debug(
            "relationships_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            count=len(relationships),
            direction=direction,
        )

        return relationships

    def get_related_entities(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        rel_type: str,
        direction: str = "outgoing",
        user_context: Optional[dict[str, Any]] = None,
    ) -> list[dict[str, Any]]:
        """
        Obtiene solo las entidades conectadas (sin información de relación).

        Útil para queries como "dame todos los contexts donde esta person es teacher".

        Args:
            tenant_key: Tenant identifier
            entity_key: Tipo de entidad origen
            key: Key de la entidad origen
            rel_type: Tipo de relación
            direction: "outgoing" o "incoming"
            user_context: Contexto del usuario

        Returns:
            Lista de entidades conectadas

        Example:
            >>> # Obtener todos los contexts donde alice es teacher
            >>> contexts = service.get_related_entities(
            ...     tenant_key="edu_demo",
            ...     entity_key="person",
            ...     key="alice",
            ...     rel_type="HAS_ROLE",
            ...     direction="outgoing"
            ... )
        """
        relationships = self.get_relationships(
            tenant_key, entity_key, key, direction, rel_type, user_context
        )

        return [rel["other"] for rel in relationships]


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_dynamic_relationship_service: Optional[DynamicRelationshipService] = None


def get_dynamic_relationship_service() -> DynamicRelationshipService:
    """
    Obtiene la instancia singleton del servicio.

    Returns:
        Instancia de DynamicRelationshipService
    """
    global _dynamic_relationship_service
    if _dynamic_relationship_service is None:
        _dynamic_relationship_service = DynamicRelationshipService()
    return _dynamic_relationship_service


# ============================================================================
# COMPATIBILITY WRAPPERS (para código que usaba servicios legacy)
# ============================================================================


def create_link(
    tenant_key: str,
    from_entity_key: str,
    from_key: str,
    rel_type: str,
    to_entity_key: str,
    to_key: str,
    properties: Optional[dict[str, Any]] = None,
    correlation_id: Optional[str] = None,  # Para compatibilidad
) -> dict[str, Any]:
    """
    Wrapper para compatibilidad con código legacy.

    Mantiene la misma firma que el servicio legacy `create_link()`.
    """
    service = get_dynamic_relationship_service()
    return service.create_link(
        tenant_key=tenant_key,
        from_entity_key=from_entity_key,
        from_key=from_key,
        rel_type=rel_type,
        to_entity_key=to_entity_key,
        to_key=to_key,
        properties=properties,
    )


def remove_link(
    tenant_key: str,
    from_entity_key: str,
    from_key: str,
    rel_type: str,
    to_entity_key: str,
    to_key: str,
    correlation_id: Optional[str] = None,  # Para compatibilidad
) -> bool:
    """
    Wrapper para compatibilidad con código legacy.

    Mantiene la misma firma que el servicio legacy `remove_link()`.
    """
    service = get_dynamic_relationship_service()
    return service.remove_link(
        tenant_key=tenant_key,
        from_entity_key=from_entity_key,
        from_key=from_key,
        rel_type=rel_type,
        to_entity_key=to_entity_key,
        to_key=to_key,
    )
