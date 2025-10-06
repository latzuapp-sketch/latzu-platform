"""
Business logic services - 100% Dynamic System.

Este módulo exporta los servicios dinámicos y helpers con type hints
para facilitar el uso de entidades comunes (Person, Context, Event).
"""

# ============================================================================
# SERVICIOS DINÁMICOS (Core)
# ============================================================================

# ============================================================================
# HELPERS CON TYPE HINTS (para entidades comunes)
# ============================================================================
from packages.core.services.dynamic_entity import (
    DynamicEntityService,
    # Context helpers
    create_context,
    # Person helpers
    create_person,
    # Tenant helpers
    create_tenant,
    get_context,
    get_dynamic_entity_service,
    get_person,
    # Event helpers
    record_event,
    update_context,
    update_person,
)
from packages.core.services.dynamic_relationship import (
    DynamicRelationshipService,
    create_link,
    get_dynamic_relationship_service,
    remove_link,
)
from packages.core.services.meta_schema import (
    MetaSchemaService,
    get_meta_schema_service,
)
from packages.core.services.policies import (
    evaluate_policy,
    parse_expression,
)

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Services
    "get_dynamic_entity_service",
    "DynamicEntityService",
    "get_dynamic_relationship_service",
    "DynamicRelationshipService",
    "get_meta_schema_service",
    "MetaSchemaService",
    # Policy functions
    "evaluate_policy",
    "parse_expression",
    # Person helpers (compatible con legacy)
    "create_person",
    "update_person",
    "get_person",
    # Context helpers (compatible con legacy)
    "create_context",
    "update_context",
    "get_context",
    # Event helpers (compatible con legacy)
    "record_event",
    # Tenant helpers
    "create_tenant",
    # Relationship helpers (compatible con legacy)
    "create_link",
    "remove_link",
]
