"""
Dynamic Entity Service - CRUD genérico basado en meta-modelo
"""

import json
from typing import Any, List, Optional
from uuid import uuid4

from packages.core.db import get_session
from packages.core.db.exceptions import PermissionDeniedError, ValidationError
from packages.core.services.meta_schema import get_meta_schema_service
from packages.core.services.policies import evaluate_policy
from packages.shared.logging import get_logger
from packages.shared.utils.datetime import now_utc

log = get_logger(__name__)


class DynamicEntityService:
    """
    Servicio CRUD completamente genérico.
    Funciona para CUALQUIER entidad definida en el meta-modelo.
    """

    def __init__(self):
        self.meta_schema = get_meta_schema_service()

    def create(
        self,
        tenant_key: str,
        entity_key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Crea una entidad de forma dinámica.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type (ej: 'assignment', 'student')
            data: Datos de la entidad
            user_context: Contexto del usuario (para permisos)

        Returns:
            Dict con la entidad creada

        Example:
            entity = dynamic.create(
                'edu_demo',
                'assignment',
                {
                    'title': 'Homework 1',
                    'description': 'Chapter 3 problems',
                    'dueDate': '2025-10-15T23:59:59Z',
                    'maxScore': 100
                },
                user_context={'role': 'teacher', 'user_key': 'prof_001'}
            )
        """
        # 1. Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # 2. Verificar permisos
        self._check_permissions(schema, "create", user_context or {}, data)

        # 3. Validar datos
        validated_data = self._validate_data(data, schema["properties"])

        # 4. Preservar key si viene en data original, o generar uno nuevo
        if "key" in data:
            validated_data["key"] = data["key"]
        elif "key" not in validated_data:
            validated_data["key"] = str(uuid4())

        # 5. Construir y ejecutar Cypher
        entity_label = schema["entity"]["label"]

        cypher = f"""
        CREATE (n:{entity_label})
        SET n.tenantKey = $tenantKey,
            n.key = $key,
            n.createdAt = $createdAt,
            n.updatedAt = $updatedAt
        """

        # Agregar propiedades dinámicamente
        params = {
            "tenantKey": tenant_key,
            "key": validated_data["key"],
            "createdAt": now_utc(),
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            if prop_key != "key":
                cypher += f",\n            n.{prop_key} = ${prop_key}"
                params[prop_key] = prop_value

        cypher += "\nRETURN n"

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            created = dict(record["n"])

        log.info(
            "entity_created",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=created["key"],
        )

        return created

    def get(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """
        Obtiene una entidad por su key.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context for permissions

        Returns:
            Dict con la entidad o None
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()

            if not record:
                return None

            entity = dict(record["n"])

        # Verificar permisos de lectura
        self._check_permissions(schema, "read", user_context or {}, entity)

        log.debug(
            "entity_retrieved",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return entity

    def list(
        self,
        tenant_key: str,
        entity_key: str,
        filters: dict[str, Any] | None = None,
        sort_by: str | None = None,
        limit: int = 100,
        offset: int = 0,
        user_context: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Lista entidades con filtros dinámicos.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            filters: Filtros dinámicos (ej: {'status': 'active'})
            sort_by: Campo para ordenar
            limit: Límite de resultados
            offset: Offset para paginación
            user_context: User context

        Returns:
            Lista de entidades
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        entity_label = schema["entity"]["label"]

        # Construir WHERE dinámicamente
        where_clauses = ["n.tenantKey = $tenantKey"]
        params = {"tenantKey": tenant_key, "limit": limit, "offset": offset}

        if filters:
            for key, value in filters.items():
                where_clauses.append(f"n.{key} = ${key}")
                params[key] = value

        # Determinar ORDER BY
        if not sort_by:
            # Usar default del schema si existe
            list_view = schema["entity"].get("listView", {})
            if isinstance(list_view, str):
                try:
                    list_view = json.loads(list_view)
                except (json.JSONDecodeError, TypeError):
                    list_view = {}
            sort_by = (
                list_view.get("defaultSort", "createdAt")
                if isinstance(list_view, dict)
                else "createdAt"
            )

        cypher = f"""
        MATCH (n:{entity_label})
        WHERE {' AND '.join(where_clauses)}
        RETURN n
        ORDER BY n.{sort_by} DESC
        SKIP $offset
        LIMIT $limit
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            entities = [dict(record["n"]) for record in result]

        log.debug(
            "entities_listed",
            tenant_key=tenant_key,
            entity_key=entity_key,
            count=len(entities),
        )

        return entities

    def update(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        data: dict[str, Any],
        user_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Actualiza una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            data: Datos a actualizar
            user_context: User context

        Returns:
            Entidad actualizada
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            raise ValidationError(f"Entity '{key}' not found")

        # Verificar permisos
        self._check_permissions(schema, "update", user_context or {}, existing)

        # Validar datos
        validated_data = self._validate_data(data, schema["properties"], is_update=True)

        # Construir SET dinámicamente
        entity_label = schema["entity"]["label"]
        set_clauses = ["n.updatedAt = $updatedAt"]
        params = {
            "tenantKey": tenant_key,
            "key": key,
            "updatedAt": now_utc(),
        }

        for prop_key, prop_value in validated_data.items():
            set_clauses.append(f"n.{prop_key} = ${prop_key}")
            params[prop_key] = prop_value

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        SET {', '.join(set_clauses)}
        RETURN n
        """

        with get_session() as session:
            result = session.run(cypher, **params)
            record = result.single()
            updated = dict(record["n"])

        log.info(
            "entity_updated",
            tenant_key=tenant_key,
            entity_key=entity_key,
            key=key,
        )

        return updated

    def delete(
        self,
        tenant_key: str,
        entity_key: str,
        key: str,
        user_context: dict[str, Any] | None = None,
    ) -> bool:
        """
        Elimina una entidad.

        Args:
            tenant_key: Tenant identifier
            entity_key: Entity type
            key: Entity key
            user_context: User context

        Returns:
            True si se eliminó, False si no existía
        """
        # Leer schema
        schema = self.meta_schema.get_entity_schema(tenant_key, entity_key)
        if not schema:
            raise ValidationError(f"Entity type '{entity_key}' not defined")

        # Verificar que existe
        existing = self.get(tenant_key, entity_key, key, user_context)
        if not existing:
            return False

        # Verificar permisos
        self._check_permissions(schema, "delete", user_context or {}, existing)

        entity_label = schema["entity"]["label"]

        cypher = f"""
        MATCH (n:{entity_label} {{tenantKey: $tenantKey, key: $key}})
        DETACH DELETE n
        RETURN count(n) as deleted
        """

        with get_session() as session:
            result = session.run(cypher, tenantKey=tenant_key, key=key)
            record = result.single()
            deleted = record["deleted"] > 0

        if deleted:
            log.info(
                "entity_deleted",
                tenant_key=tenant_key,
                entity_key=entity_key,
                key=key,
            )

        return deleted

    # ========================================================================
    # PRIVATE METHODS - Validación y Permisos
    # ========================================================================

    def _validate_data(
        self,
        data: dict[str, Any],
        prop_defs: List[dict[str, Any]],
        is_update: bool = False,
    ) -> dict[str, Any]:
        """Valida datos contra PropDef."""
        validated = {}
        errors = []

        for prop_def in prop_defs:
            key = prop_def["key"]
            value = data.get(key)

            # Check required (solo en create, no en update)
            if not is_update and prop_def.get("required") and value is None:
                errors.append(f"'{key}' is required")
                continue

            # Si no viene el valor en update, skip
            if value is None:
                continue

            # Validate type
            expected_type = prop_def["type"]
            if not self._check_type(value, expected_type):
                errors.append(f"'{key}' must be of type {expected_type}")
                continue

            # Apply validations
            validations = prop_def.get("validations")
            if validations:
                if isinstance(validations, str):
                    validations = json.loads(validations)

                val_errors = self._apply_validations(key, value, validations)
                errors.extend(val_errors)

            validated[key] = value

        if errors:
            raise ValidationError(", ".join(errors))

        return validated

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Verifica el tipo de un valor."""
        type_checks = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int),
            "float": lambda v: isinstance(v, int | float),
            "boolean": lambda v: isinstance(v, bool),
            "date": lambda v: isinstance(v, str),  # Simplified
            "datetime": lambda v: isinstance(v, str),  # Simplified
            "json": lambda v: isinstance(v, dict | list),
        }

        checker = type_checks.get(expected_type)
        return checker(value) if checker else True

    def _apply_validations(self, key: str, value: Any, validations: dict[str, Any]) -> List[str]:
        """Aplica validaciones de un PropDef."""
        errors = []

        # Enum validation (works for any type)
        if "enum" in validations:
            allowed_values = validations["enum"]
            if value not in allowed_values:
                errors.append(f"'{key}' must be one of: {', '.join(map(str, allowed_values))}")

        # String validations
        if isinstance(value, str):
            if "minLength" in validations and len(value) < validations["minLength"]:
                errors.append(f"'{key}' must be at least {validations['minLength']} characters")
            if "maxLength" in validations and len(value) > validations["maxLength"]:
                errors.append(f"'{key}' must be at most {validations['maxLength']} characters")
            if "pattern" in validations:
                import re

                if not re.match(validations["pattern"], value):
                    errors.append(f"'{key}' format is invalid")

        # Number validations
        if isinstance(value, int | float):
            if "min" in validations and value < validations["min"]:
                errors.append(f"'{key}' must be at least {validations['min']}")
            if "max" in validations and value > validations["max"]:
                errors.append(f"'{key}' must be at most {validations['max']}")

        return errors

    def _check_permissions(
        self,
        schema: dict[str, Any],
        action: str,
        user_context: dict[str, Any],
        entity_data: dict[str, Any],
    ):
        """Verifica permisos usando Policy nodes."""

        # 1. Check permissions básicas del EntityDef
        permissions = schema["entity"].get("permissions", {})
        if isinstance(permissions, str):
            permissions = json.loads(permissions)

        allowed_roles = permissions.get(action, [])

        user_role = user_context.get("role")
        if allowed_roles and user_role not in allowed_roles:
            log.warning(
                "permission_denied",
                action=action,
                user_role=user_role,
                allowed_roles=allowed_roles,
            )
            raise PermissionDeniedError(f"Role '{user_role}' cannot {action} this entity")

        # 2. Check Policy nodes avanzadas
        policies = schema.get("policies", [])
        for policy in policies:
            if policy.get("action") == action or policy.get("scope") == "entity":
                expression = policy.get("expression")
                if expression:
                    # Preparar contexto para evaluación
                    context = {
                        "user": user_context,
                        "entity": entity_data,
                        "role": user_role,
                    }

                    # Evaluar política
                    allowed = evaluate_policy(expression, context)
                    if not allowed:
                        error_msg = policy.get("errorMessage", "Access denied by policy")
                        raise PermissionDeniedError(error_msg)


# Singleton instance
_dynamic_entity_service: Optional[DynamicEntityService] = None


def get_dynamic_entity_service() -> DynamicEntityService:
    """Get singleton instance of DynamicEntityService."""
    global _dynamic_entity_service
    if _dynamic_entity_service is None:
        _dynamic_entity_service = DynamicEntityService()
    return _dynamic_entity_service


# ============================================================================
# TYPE-SAFE HELPERS (para entidades comunes)
# ============================================================================
# Estos helpers proporcionan type hints para las entidades core (Person,
# Context, Event) mientras usan el sistema dinámico internamente.
# Facilitan la migración desde servicios legacy.
# ============================================================================


def create_person(
    tenant_key: str,
    key: str,
    name: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    metadata: Optional[dict] = None,
    user_context: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Crea una Person usando el sistema dinámico.

    Helper con type hints que facilita la migración desde upsert_person().

    Args:
        tenant_key: Tenant identifier
        key: Person key (unique within tenant)
        name: Person name
        email: Email address (validated by PropDef)
        phone: Phone number
        metadata: Additional metadata
        user_context: User context for permissions

    Returns:
        Created person as dict

    Example:
        >>> person = create_person(
        ...     tenant_key="edu_demo",
        ...     key="alice",
        ...     name="Alice Smith",
        ...     email="alice@example.com"
        ... )
    """
    service = get_dynamic_entity_service()
    return service.create(
        tenant_key=tenant_key,
        entity_key="person",
        data={
            "key": key,
            "name": name,
            "email": email,
            "phone": phone,
            "metadata": metadata,
        },
        user_context=user_context or {},
    )


def update_person(
    tenant_key: str,
    key: str,
    name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    metadata: Optional[dict] = None,
    user_context: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Actualiza una Person existente.

    Args:
        tenant_key: Tenant identifier
        key: Person key
        name: New name (optional)
        email: New email (optional)
        phone: New phone (optional)
        metadata: New metadata (optional)
        user_context: User context

    Returns:
        Updated person as dict
    """
    service = get_dynamic_entity_service()
    data = {}
    if name is not None:
        data["name"] = name
    if email is not None:
        data["email"] = email
    if phone is not None:
        data["phone"] = phone
    if metadata is not None:
        data["metadata"] = metadata

    return service.update(
        tenant_key=tenant_key,
        entity_key="person",
        key=key,
        data=data,
        user_context=user_context or {},
    )


def get_person(
    tenant_key: str,
    key: str,
    user_context: Optional[dict[str, Any]] = None,
) -> Optional[dict[str, Any]]:
    """
    Obtiene una Person por su key.

    Args:
        tenant_key: Tenant identifier
        key: Person key
        user_context: User context

    Returns:
        Person as dict or None if not found
    """
    service = get_dynamic_entity_service()
    return service.get(
        tenant_key=tenant_key,
        entity_key="person",
        key=key,
        user_context=user_context or {},
    )


def create_context(
    tenant_key: str,
    key: str,
    name: str,
    type: str,
    description: Optional[str] = None,
    metadata: Optional[dict] = None,
    user_context: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Crea un Context usando el sistema dinámico.

    Helper con type hints que facilita la migración desde upsert_context().

    Args:
        tenant_key: Tenant identifier
        key: Context key (unique within tenant)
        name: Context name
        type: Context type (validated by PropDef enum)
        description: Context description
        metadata: Additional metadata
        user_context: User context for permissions

    Returns:
        Created context as dict

    Example:
        >>> context = create_context(
        ...     tenant_key="edu_demo",
        ...     key="math_101",
        ...     name="Mathematics 101",
        ...     type="course"
        ... )
    """
    service = get_dynamic_entity_service()
    return service.create(
        tenant_key=tenant_key,
        entity_key="context",
        data={
            "key": key,
            "name": name,
            "type": type,
            "description": description,
            "metadata": metadata,
        },
        user_context=user_context or {},
    )


def update_context(
    tenant_key: str,
    key: str,
    name: Optional[str] = None,
    type: Optional[str] = None,
    description: Optional[str] = None,
    metadata: Optional[dict] = None,
    user_context: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Actualiza un Context existente.

    Args:
        tenant_key: Tenant identifier
        key: Context key
        name: New name (optional)
        type: New type (optional)
        description: New description (optional)
        metadata: New metadata (optional)
        user_context: User context

    Returns:
        Updated context as dict
    """
    service = get_dynamic_entity_service()
    data = {}
    if name is not None:
        data["name"] = name
    if type is not None:
        data["type"] = type
    if description is not None:
        data["description"] = description
    if metadata is not None:
        data["metadata"] = metadata

    return service.update(
        tenant_key=tenant_key,
        entity_key="context",
        key=key,
        data=data,
        user_context=user_context or {},
    )


def get_context(
    tenant_key: str,
    key: str,
    user_context: Optional[dict[str, Any]] = None,
) -> Optional[dict[str, Any]]:
    """
    Obtiene un Context por su key.

    Args:
        tenant_key: Tenant identifier
        key: Context key
        user_context: User context

    Returns:
        Context as dict or None if not found
    """
    service = get_dynamic_entity_service()
    return service.get(
        tenant_key=tenant_key,
        entity_key="context",
        key=key,
        user_context=user_context or {},
    )


def record_event(
    tenant_key: str,
    action: str,
    actor_key: Optional[str] = None,
    target_key: Optional[str] = None,
    context_key: Optional[str] = None,
    metadata: Optional[dict] = None,
    user_context: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Registra un Event usando el sistema dinámico.

    Helper con type hints que facilita la migración desde record_event().

    Args:
        tenant_key: Tenant identifier
        action: Event action/type
        actor_key: Key of the person who triggered the event
        target_key: Key of the target entity
        context_key: Key of the context where event occurred
        metadata: Additional event metadata (will be stored as JSON string)
        user_context: User context

    Returns:
        Created event as dict

    Example:
        >>> event = record_event(
        ...     tenant_key="edu_demo",
        ...     action="user_login",
        ...     actor_key="alice",
        ...     metadata={"ip": "192.168.1.1"}
        ... )
    """
    from uuid import uuid4

    service = get_dynamic_entity_service()
    return service.create(
        tenant_key=tenant_key,
        entity_key="event",
        data={
            "key": str(uuid4()),  # Events always have unique keys
            "action": action,
            "actorKey": actor_key,
            "targetKey": target_key,
            "contextKey": context_key,
            "timestamp": now_utc(),
            "metadata": json.dumps(metadata) if metadata else None,  # Convert to JSON string
        },
        user_context=user_context or {},
    )


def create_tenant(
    tenant_key: str,
    name: str,
    description: Optional[str] = None,
    metadata: Optional[dict] = None,
) -> dict[str, Any]:
    """
    Crea un Tenant usando el sistema dinámico.

    Args:
        tenant_key: Unique tenant identifier
        name: Tenant name
        description: Tenant description
        metadata: Additional metadata

    Returns:
        Created tenant as dict

    Example:
        >>> tenant = create_tenant(
        ...     tenant_key="edu_demo",
        ...     name="Education Demo",
        ...     description="Demo tenant for education system"
        ... )
    """
    service = get_dynamic_entity_service()

    # Tenant es especial - no usa EntityDef, es parte del meta-modelo
    # Usamos query directa
    cypher = """
    MERGE (t:Tenant {key: $key})
    ON CREATE SET
        t.name = $name,
        t.description = $description,
        t.metadata = $metadata,
        t.createdAt = $createdAt,
        t.updatedAt = $updatedAt,
        t.version = 1
    ON MATCH SET
        t.name = $name,
        t.description = coalesce($description, t.description),
        t.metadata = coalesce($metadata, t.metadata),
        t.updatedAt = $updatedAt,
        t.version = coalesce(t.version, 1) + 1
    RETURN t
    """

    with get_session() as session:
        result = session.run(
            cypher,
            key=tenant_key,
            name=name,
            description=description,
            metadata=str(metadata) if metadata else None,
            createdAt=now_utc(),
            updatedAt=now_utc(),
        )
        record = result.single()
        tenant = dict(record["t"])

    log.info("tenant_created", tenant_key=tenant_key, name=name)

    return tenant
