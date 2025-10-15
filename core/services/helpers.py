"""
Type-safe helper functions for common entity operations.

These provide a more ergonomic interface for creating common entities
while using the dynamic system under the hood.
"""

import asyncio
from typing import Any

from core.services.dynamic_entity import get_dynamic_entity_service
from core.services.dynamic_relationship import get_dynamic_relationship_service
from shared.utils.datetime import utc_now_str


def create_person(
    tenant_key: str,
    key: str,
    name: str,
    email: str | None = None,
    phone: str | None = None,
    user_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a person entity."""
    service = get_dynamic_entity_service()

    data = {"key": key, "name": name}
    if email:
        data["email"] = email
    if phone:
        data["phone"] = phone

    # Run async in sync context
    return asyncio.run(
        service.create(
            tenant_key=tenant_key,
            entity_key="person",
            data=data,
            user_context=user_context or {},
        )
    )


def create_context(
    tenant_key: str,
    key: str,
    name: str,
    type: str,
    description: str | None = None,
    user_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a context entity."""
    service = get_dynamic_entity_service()

    data = {"key": key, "name": name, "type": type}
    if description:
        data["description"] = description

    return asyncio.run(
        service.create(
            tenant_key=tenant_key,
            entity_key="context",
            data=data,
            user_context=user_context or {},
        )
    )


def record_event(
    tenant_key: str,
    action: str,
    actor_key: str | None = None,
    target_type: str | None = None,
    target_key: str | None = None,
    context_key: str | None = None,
    correlation_id: str | None = None,
    metadata: dict[str, Any] | None = None,
    user_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Record an event."""
    import uuid

    service = get_dynamic_entity_service()

    data = {
        "key": f"evt_{uuid.uuid4().hex[:12]}",
        "action": action,
        "timestamp": utc_now_str(),
    }

    if actor_key:
        data["actorKey"] = actor_key
    if target_type:
        data["targetType"] = target_type
    if target_key:
        data["targetKey"] = target_key
    if correlation_id:
        data["correlationId"] = correlation_id
    if metadata:
        data["metadata"] = metadata

    return asyncio.run(
        service.create(
            tenant_key=tenant_key,
            entity_key="event",
            data=data,
            user_context=user_context or {},
        )
    )


def create_link(
    tenant_key: str,
    from_entity_key: str,
    from_key: str,
    rel_type: str,
    to_entity_key: str,
    to_key: str,
    properties: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a relationship between two entities."""
    service = get_dynamic_relationship_service()

    return asyncio.run(
        service.create_link(
            tenant_key=tenant_key,
            from_entity_key=from_entity_key,
            from_key=from_key,
            rel_type=rel_type,
            to_entity_key=to_entity_key,
            to_key=to_key,
            properties=properties or {},
        )
    )


def create_tenant(
    tenant_key: str,
    name: str,
    description: str | None = None,
) -> dict[str, Any]:
    """Create a new tenant."""
    from core.db import get_driver
    from shared.config import get_settings

    settings = get_settings()
    driver = get_driver()

    query = """
    MERGE (t:Tenant {key: $key})
    SET t.name = $name,
        t.description = $description,
        t.createdAt = coalesce(t.createdAt, datetime()),
        t.updatedAt = datetime()
    RETURN t {
        .key,
        .name,
        .description,
        createdAt: toString(t.createdAt),
        updatedAt: toString(t.updatedAt)
    } as tenant
    """

    with driver.session(database=settings.neo4j_database) as session:
        result = session.run(
            query,
            key=tenant_key,
            name=name,
            description=description,
        )
        record = result.single()
        return dict(record["tenant"])
