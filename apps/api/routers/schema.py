"""
Schema API - Endpoints para leer y crear el meta-modelo
"""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.services.meta_schema import get_meta_schema_service
from shared.logging import get_logger

log = get_logger(__name__)

router = APIRouter()


# ==========================================
# Request Models
# ==========================================


class PropertyDefinition(BaseModel):
    """Property definition for entity."""

    key: str = Field(..., description="Property key (e.g., 'name', 'email')")
    type: str = Field(..., description="Data type: string, number, integer, boolean, json")
    required: bool = Field(default=False, description="Is this property required?")
    default_value: Any = Field(default=None, description="Default value", alias="defaultValue")
    validations: dict[str, Any] = Field(
        default_factory=dict,
        description="Validation rules: minLength, maxLength, min, max, pattern, enum",
    )
    ui: dict[str, Any] = Field(
        default_factory=dict,
        description="UI configuration: widget, label, placeholder, order, showInList",
    )


class EntityDefinitionCreate(BaseModel):
    """Request to create a new entity definition."""

    key: str = Field(..., description="Entity key (e.g., 'project', 'task')")
    label: str = Field(..., description="Display name (e.g., 'Project')")
    label_plural: str = Field(
        ..., description="Plural form (e.g., 'Projects')", alias="labelPlural"
    )
    icon: str = Field(default="📦", description="Icon/emoji for UI")
    color: str = Field(default="#3B82F6", description="Color for UI (hex)")
    description: str = Field(default="", description="Entity description")
    list_view: dict[str, Any] = Field(
        default_factory=dict,
        description="List view config: defaultSort, defaultColumns",
        alias="listView",
    )
    permissions: dict[str, list[str]] = Field(
        default_factory=dict, description="Permissions: create, read, update, delete"
    )
    properties: list[PropertyDefinition] = Field(
        default_factory=list, description="Entity properties"
    )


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


@router.post("/api/schema/{tenant_key}/entities")
async def create_entity_definition(
    tenant_key: str, entity: EntityDefinitionCreate
) -> dict[str, Any]:
    """
    Create a new entity definition dynamically.

    **This is what makes Latzu AI-friendly!** 🤖

    The AI can create new entity types by calling this endpoint.
    No code generation, no deployment needed.

    **Example:**
    ```json
    POST /api/schema/my_company/entities
    {
      "key": "project",
      "label": "Project",
      "labelPlural": "Projects",
      "icon": "📁",
      "color": "#3B82F6",
      "description": "A project or initiative",
      "listView": {
        "defaultSort": "name",
        "defaultColumns": ["name", "status", "budget"]
      },
      "permissions": {
        "create": ["admin", "manager"],
        "read": ["admin", "manager", "employee"],
        "update": ["admin", "manager"],
        "delete": ["admin"]
      },
      "properties": [
        {
          "key": "name",
          "type": "string",
          "required": true,
          "validations": {"minLength": 3, "maxLength": 100},
          "ui": {"widget": "text-input", "label": "Project Name", "order": 1}
        },
        {
          "key": "status",
          "type": "string",
          "required": true,
          "validations": {"enum": ["planning", "active", "completed"]},
          "ui": {"widget": "select", "label": "Status", "order": 2}
        },
        {
          "key": "budget",
          "type": "number",
          "required": false,
          "validations": {"min": 0},
          "ui": {"widget": "number-input", "label": "Budget", "order": 3}
        }
      ]
    }
    ```

    After this, you can immediately use:
    - `POST /api/my_company/project` - Create project instances
    - `GET /api/my_company/project` - List projects
    - `GET /api/schema/my_company/project` - Get project schema
    """
    try:
        service = get_meta_schema_service()

        # Create the entity definition
        result = await service.create_full_entity_def(
            tenant_key=tenant_key, entity_data=entity.model_dump(by_alias=True)
        )

        log.info(
            "entity_definition_created",
            tenant_key=tenant_key,
            entity_key=entity.key,
            properties_count=len(entity.properties),
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        log.error("entity_creation_error", error=str(e), error_type=type(e).__name__)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
