"""
Relationships API Router - Gestión dinámica de relaciones entre entidades.

Este router proporciona endpoints para crear, eliminar y consultar
relaciones entre cualquier tipo de entidades definidas en el meta-modelo.
"""

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from packages.core.db.exceptions import ValidationError
from packages.core.services.dynamic_relationship import get_dynamic_relationship_service
from packages.shared.logging import get_logger

log = get_logger(__name__)

router = APIRouter()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================


class CreateRelationshipRequest(BaseModel):
    """Request para crear una relación."""

    fromEntity: str = Field(..., description="Tipo de entidad origen (ej: 'person')")
    fromKey: str = Field(..., description="Key de la entidad origen")
    relType: str = Field(..., description="Tipo de relación (ej: 'HAS_ROLE')")
    toEntity: str = Field(..., description="Tipo de entidad destino (ej: 'context')")
    toKey: str = Field(..., description="Key de la entidad destino")
    properties: Optional[dict[str, Any]] = Field(
        None, description="Propiedades adicionales de la relación"
    )

    class Config:
        schema_extra = {
            "example": {
                "fromEntity": "person",
                "fromKey": "alice",
                "relType": "HAS_ROLE",
                "toEntity": "context",
                "toKey": "math_101",
                "properties": {"role": "teacher", "since": "2025-01-01"},
            }
        }


class DeleteRelationshipRequest(BaseModel):
    """Request para eliminar una relación."""

    fromEntity: str
    fromKey: str
    relType: str
    toEntity: str
    toKey: str


class RelationshipResponse(BaseModel):
    """Response con información de una relación."""

    type: str
    direction: Optional[str] = None
    from_: dict[str, Any] = Field(..., alias="from")
    to: dict[str, Any]
    properties: dict[str, Any] = {}

    class Config:
        allow_population_by_field_name = True


# ============================================================================
# MOCK AUTHENTICATION (reemplazar con auth real)
# ============================================================================


async def get_current_user() -> dict[str, Any]:
    """
    Placeholder para autenticación.

    En producción, esto debería:
    1. Validar JWT token
    2. Obtener usuario de la base de datos
    3. Verificar permisos
    """
    return {
        "user_key": "current_user",
        "role": "admin",  # En producción, leer del JWT/session
    }


# ============================================================================
# ENDPOINTS
# ============================================================================


@router.post(
    "/api/{tenant_key}/relationships",
    status_code=status.HTTP_201_CREATED,
    response_model=dict[str, Any],
    summary="Crear relación entre entidades",
    description="""
    Crea una relación entre dos entidades existentes.

    La relación puede tener propiedades adicionales que se almacenan
    como atributos de la relación en Neo4j.

    **Ejemplos de uso:**
    - Asignar rol: (Person)-[HAS_ROLE {role: "teacher"}]->(Context)
    - Pertenencia: (Person)-[MEMBER_OF {since: "2025-01-01"}]->(Context)
    - Autoría: (Person)-[CREATED]->(Assignment)
    """,
)
async def create_relationship(
    tenant_key: str,
    data: CreateRelationshipRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    """
    Crea una relación entre dos entidades.
    """
    try:
        service = get_dynamic_relationship_service()

        result = service.create_link(
            tenant_key=tenant_key,
            from_entity_key=data.fromEntity,
            from_key=data.fromKey,
            rel_type=data.relType,
            to_entity_key=data.toEntity,
            to_key=data.toKey,
            properties=data.properties,
            user_context=user,
        )

        log.info(
            "api_relationship_created",
            tenant_key=tenant_key,
            rel_type=data.relType,
            from_entity=data.fromEntity,
            to_entity=data.toEntity,
        )

        return result

    except ValidationError as e:
        log.warning("api_relationship_validation_error", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        log.error(
            "api_create_relationship_error",
            error=str(e),
            error_type=type(e).__name__,
        )
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete(
    "/api/{tenant_key}/relationships",
    status_code=status.HTTP_200_OK,
    response_model=dict[str, bool],
    summary="Eliminar relación",
    description="""
    Elimina una relación específica entre dos entidades.

    La relación se identifica por:
    - Nodo origen (tipo + key)
    - Tipo de relación
    - Nodo destino (tipo + key)
    """,
)
async def delete_relationship(
    tenant_key: str,
    data: DeleteRelationshipRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, bool]:
    """
    Elimina una relación entre dos entidades.
    """
    try:
        service = get_dynamic_relationship_service()

        deleted = service.remove_link(
            tenant_key=tenant_key,
            from_entity_key=data.fromEntity,
            from_key=data.fromKey,
            rel_type=data.relType,
            to_entity_key=data.toEntity,
            to_key=data.toKey,
            user_context=user,
        )

        if not deleted:
            log.info(
                "api_relationship_not_found",
                tenant_key=tenant_key,
                rel_type=data.relType,
            )
            raise HTTPException(status_code=404, detail="Relationship not found")

        log.info(
            "api_relationship_deleted",
            tenant_key=tenant_key,
            rel_type=data.relType,
        )

        return {"deleted": True}

    except HTTPException:
        raise

    except Exception as e:
        log.error("api_delete_relationship_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/api/{tenant_key}/{entity_key}/{key}/relationships",
    status_code=status.HTTP_200_OK,
    response_model=list[dict[str, Any]],
    summary="Obtener relaciones de una entidad",
    description="""
    Obtiene todas las relaciones de una entidad específica.

    **Parámetros de query:**
    - `direction`: "outgoing" (salientes), "incoming" (entrantes), "both" (ambas)
    - `rel_type`: Filtrar por tipo específico de relación (opcional)

    **Ejemplo:**
    ```
    GET /api/edu_demo/person/alice/relationships?direction=outgoing&rel_type=HAS_ROLE
    ```

    Esto devuelve todas las relaciones HAS_ROLE donde alice es el origen.
    """,
)
async def get_entity_relationships(
    tenant_key: str,
    entity_key: str,
    key: str,
    direction: str = Query(
        "both", regex="^(outgoing|incoming|both)$", description="Dirección de las relaciones"
    ),
    rel_type: Optional[str] = Query(None, description="Tipo de relación para filtrar (opcional)"),
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    """
    Obtiene todas las relaciones de una entidad.
    """
    try:
        service = get_dynamic_relationship_service()

        relationships = service.get_relationships(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            direction=direction,
            rel_type=rel_type,
            user_context=user,
        )

        log.debug(
            "api_relationships_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            count=len(relationships),
        )

        return relationships

    except Exception as e:
        log.error("api_get_relationships_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/api/{tenant_key}/{entity_key}/{key}/related/{rel_type}",
    status_code=status.HTTP_200_OK,
    response_model=list[dict[str, Any]],
    summary="Obtener entidades relacionadas",
    description="""
    Obtiene solo las entidades conectadas por un tipo específico de relación.

    Útil para queries como:
    - "Dame todos los contexts donde esta person es teacher"
    - "Dame todas las persons que son members de este context"

    **Ejemplo:**
    ```
    GET /api/edu_demo/person/alice/related/HAS_ROLE?direction=outgoing
    ```

    Devuelve los contexts donde alice tiene un rol.
    """,
)
async def get_related_entities(
    tenant_key: str,
    entity_key: str,
    key: str,
    rel_type: str,
    direction: str = Query(
        "outgoing", regex="^(outgoing|incoming)$", description="Dirección de las relaciones"
    ),
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    """
    Obtiene solo las entidades conectadas (sin información de relación).
    """
    try:
        service = get_dynamic_relationship_service()

        entities = service.get_related_entities(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            rel_type=rel_type,
            direction=direction,
            user_context=user,
        )

        log.debug(
            "api_related_entities_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            rel_type=rel_type,
            count=len(entities),
        )

        return entities

    except Exception as e:
        log.error("api_get_related_entities_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


# ============================================================================
# HEALTH CHECK
# ============================================================================


@router.get(
    "/api/{tenant_key}/relationships/health",
    status_code=status.HTTP_200_OK,
    summary="Health check del servicio de relaciones",
)
async def relationships_health() -> dict[str, str]:
    """
    Health check endpoint para verificar que el servicio está funcionando.
    """
    return {
        "status": "healthy",
        "service": "DynamicRelationshipService",
        "version": "1.0.0",
    }
