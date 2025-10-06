"""
Schema API - Endpoints para leer el meta-modelo
"""

from typing import Any

from fastapi import APIRouter, HTTPException

from packages.core.services.meta_schema import get_meta_schema_service
from packages.shared.logging import get_logger

log = get_logger(__name__)

router = APIRouter()


@router.get("/api/schema/{tenant_key}/{entity_key}")
async def get_entity_schema(tenant_key: str, entity_key: str) -> dict[str, Any]:
    """
    Obtiene el schema completo de una entidad.

    **El frontend usa este endpoint para saber cómo renderizar la UI.**

    **Ejemplo:**
    ```
    GET /api/schema/edu_demo/assignment
    ```

    **Response:**
    ```json
    {
      "entity": {
        "key": "assignment",
        "label": "Assignment",
        "icon": "📝",
        "color": "#3B82F6",
        "permissions": {"create": ["teacher"], "read": ["student", "teacher"]}
      },
      "properties": [
        {
          "key": "title",
          "type": "string",
          "required": true,
          "ui": {
            "widget": "text-input",
            "label": "Title",
            "order": 1,
            "showInList": true
          }
        },
        {
          "key": "maxScore",
          "type": "integer",
          "required": true,
          "validations": {"min": 0, "max": 100},
          "ui": {
            "widget": "number-input",
            "label": "Max Score",
            "order": 4
          }
        }
      ],
      "relationships": [...],
      "policies": [...]
    }
    ```

    El frontend lee esto y genera la UI dinámicamente:
    - Formularios con los campos correctos
    - Validaciones en el cliente
    - Tablas con las columnas apropiadas
    - Permisos de botones (mostrar/ocultar)
    """
    try:
        service = get_meta_schema_service()

        schema = await service.get_entity_schema(tenant_key, entity_key)

        if not schema:
            raise HTTPException(
                status_code=404,
                detail=f"Entity schema '{entity_key}' not found for tenant '{tenant_key}'",
            )

        log.debug(
            "schema_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            properties_count=len(schema["properties"]),
        )

        return schema

    except HTTPException:
        raise

    except Exception as e:
        log.error("schema_retrieval_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/api/schema/{tenant_key}")
async def list_entity_schemas(tenant_key: str) -> list[dict[str, Any]]:
    """
    Lista todas las entidades disponibles para un tenant.

    **Ejemplo:**
    ```
    GET /api/schema/edu_demo
    ```

    **Response:**
    ```json
    [
      {
        "key": "assignment",
        "label": "Assignment",
        "icon": "📝",
        "properties_count": 4
      },
      {
        "key": "student",
        "label": "Student",
        "icon": "👨‍🎓",
        "properties_count": 5
      }
    ]
    ```

    El frontend usa esto para construir menús de navegación dinámicos.
    """
    try:
        service = get_meta_schema_service()

        entities = await service.list_entities(tenant_key)

        log.debug(
            "schemas_listed",
            tenant_key=tenant_key,
            count=len(entities),
        )

        return entities

    except Exception as e:
        log.error("schemas_list_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
