"""
Dynamic API Endpoints - Funciona para CUALQUIER entidad
"""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.dynamic_entity import get_dynamic_entity_service
from packages.shared.logging import get_logger

log = get_logger(__name__)

router = APIRouter()


# Mock para obtener user context (reemplazar con auth real)
async def get_current_user() -> dict[str, Any]:
    """Placeholder for authentication. Replace with real auth."""
    return {
        "user_key": "current_user",
        "role": "teacher",  # En producción, leer del JWT/session
    }


@router.post("/api/{tenant_key}/{entity_key}")
async def create_entity(
    tenant_key: str,
    entity_key: str,
    data: dict[str, Any],
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    """
    Endpoint genérico para CREAR cualquier entidad.

    **Ejemplos:**
    ```
    POST /api/edu_demo/assignment
    {
        "title": "Homework 1",
        "description": "Chapter 3 problems",
        "dueDate": "2025-10-15T23:59:59Z",
        "maxScore": 100
    }

    POST /api/edu_demo/student
    {
        "name": "John Doe",
        "email": "john@example.com",
        "grade": 10
    }
    ```

    El comportamiento se define en Neo4j (EntityDef + PropDef),
    NO en código hardcodeado.
    """
    try:
        service = get_dynamic_entity_service()

        result = await service.create(
            tenant_key=tenant_key,
            entity_key=entity_key,
            data=data,
            user_context=user,
        )

        log.info(
            "api_entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            entity_id=result.get("key"),
        )

        return result

    except ValidationError as e:
        log.warning("api_validation_error", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))

    except PermissionDeniedError as e:
        log.warning("api_permission_denied", error=str(e))
        raise HTTPException(status_code=403, detail=str(e))

    except Exception as e:
        log.error("api_create_error", error=str(e), error_type=type(e).__name__)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/api/{tenant_key}/{entity_key}/{key}")
async def get_entity(
    tenant_key: str,
    entity_key: str,
    key: str,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    """
    Endpoint genérico para OBTENER una entidad por key.

    **Ejemplo:**
    ```
    GET /api/edu_demo/assignment/hw_001
    GET /api/edu_demo/student/john_doe
    ```
    """
    try:
        service = get_dynamic_entity_service()

        result = await service.get(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            user_context=user,
        )

        if not result:
            raise HTTPException(status_code=404, detail="Entity not found")

        return result

    except PermissionDeniedError as e:
        raise HTTPException(status_code=403, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        log.error("api_get_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/api/{tenant_key}/{entity_key}")
async def list_entities(
    tenant_key: str,
    entity_key: str,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    sort_by: str | None = None,
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    """
    Endpoint genérico para LISTAR entidades.

    **Ejemplo:**
    ```
    GET /api/edu_demo/assignment?limit=10&sort_by=dueDate
    GET /api/edu_demo/student?limit=50&offset=100
    ```

    Query params adicionales se usan como filtros:
    ```
    GET /api/edu_demo/assignment?status=active&maxScore=100
    ```
    """
    try:
        service = get_dynamic_entity_service()

        # TODO: Extraer filtros adicionales de query params
        filters = {}

        result = await service.list(
            tenant_key=tenant_key,
            entity_key=entity_key,
            filters=filters,
            sort_by=sort_by,
            limit=limit,
            offset=offset,
            user_context=user,
        )

        return result

    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        log.error("api_list_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/api/{tenant_key}/{entity_key}/{key}")
async def update_entity(
    tenant_key: str,
    entity_key: str,
    key: str,
    data: dict[str, Any],
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    """
    Endpoint genérico para ACTUALIZAR una entidad.

    **Ejemplo:**
    ```
    PUT /api/edu_demo/assignment/hw_001
    {
        "maxScore": 120,
        "dueDate": "2025-10-20T23:59:59Z"
    }
    ```
    """
    try:
        service = get_dynamic_entity_service()

        result = await service.update(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            data=data,
            user_context=user,
        )

        log.info(
            "api_entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return result

    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except PermissionDeniedError as e:
        raise HTTPException(status_code=403, detail=str(e))

    except Exception as e:
        log.error("api_update_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/api/{tenant_key}/{entity_key}/{key}")
async def delete_entity(
    tenant_key: str,
    entity_key: str,
    key: str,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, bool]:
    """
    Endpoint genérico para ELIMINAR una entidad.

    **Ejemplo:**
    ```
    DELETE /api/edu_demo/assignment/hw_001
    ```
    """
    try:
        service = get_dynamic_entity_service()

        deleted = await service.delete(
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
            user_context=user,
        )

        if not deleted:
            raise HTTPException(status_code=404, detail="Entity not found")

        log.info(
            "api_entity_deleted",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return {"deleted": True}

    except PermissionDeniedError as e:
        raise HTTPException(status_code=403, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        log.error("api_delete_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
