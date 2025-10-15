#!/usr/bin/env python3
"""
Bootstrap Core Entities - Migra Person, Context, Event al meta-modelo

Esto crea los EntityDef + PropDef en Neo4j para las entidades core.
Después de esto, pueden usarse tanto con los services legacy como con el sistema dinámico.
"""

import json
import sys

from core.db import close_driver, get_driver
from shared.config import get_settings
from shared.logging import get_logger, setup_logging

setup_logging()
log = get_logger(__name__)


CORE_ENTITIES = {
    "person": {
        "label": "Person",
        "labelPlural": "People",
        "icon": "👤",
        "color": "#10B981",
        "description": "Individual person in the system",
        "listView": {"defaultSort": "name", "defaultColumns": ["name", "email", "phone"]},
        "permissions": {
            "create": ["admin", "teacher"],
            "read": ["admin", "teacher", "student"],
            "update": ["admin", "teacher"],
            "delete": ["admin"],
        },
        "properties": [
            {
                "key": "name",
                "type": "string",
                "required": True,
                "validations": {"minLength": 2, "maxLength": 100},
                "ui": {
                    "widget": "text-input",
                    "label": "Full Name",
                    "placeholder": "e.g., John Doe",
                    "order": 1,
                    "showInList": True,
                    "searchable": True,
                },
            },
            {
                "key": "email",
                "type": "string",
                "required": False,
                "validations": {"pattern": r"^[\w\.-]+@[\w\.-]+\.\w+$"},
                "ui": {
                    "widget": "email-input",
                    "label": "Email",
                    "placeholder": "user@example.com",
                    "order": 2,
                    "showInList": True,
                    "searchable": True,
                },
            },
            {
                "key": "phone",
                "type": "string",
                "required": False,
                "validations": {"pattern": r"^\+?[\d\s\-\(\)]+$"},
                "ui": {
                    "widget": "text-input",
                    "label": "Phone",
                    "placeholder": "+1234567890",
                    "order": 3,
                    "showInList": True,
                },
            },
            {
                "key": "metadata",
                "type": "json",
                "required": False,
                "ui": {
                    "widget": "json-editor",
                    "label": "Metadata",
                    "helpText": "Additional custom data in JSON format",
                    "order": 10,
                    "showInList": False,
                },
            },
        ],
    },
    "context": {
        "label": "Context",
        "labelPlural": "Contexts",
        "icon": "🏢",
        "color": "#3B82F6",
        "description": "Organization, group, or context (course, department, etc.)",
        "listView": {"defaultSort": "name", "defaultColumns": ["name", "type", "description"]},
        "permissions": {
            "create": ["admin", "teacher"],
            "read": ["admin", "teacher", "student"],
            "update": ["admin", "teacher"],
            "delete": ["admin"],
        },
        "properties": [
            {
                "key": "name",
                "type": "string",
                "required": True,
                "validations": {"minLength": 2, "maxLength": 100},
                "ui": {
                    "widget": "text-input",
                    "label": "Name",
                    "placeholder": "e.g., Mathematics 101",
                    "order": 1,
                    "showInList": True,
                    "searchable": True,
                },
            },
            {
                "key": "type",
                "type": "string",
                "required": True,
                "validations": {
                    "enum": ["course", "organization", "department", "project", "group"]
                },
                "ui": {
                    "widget": "select",
                    "label": "Type",
                    "options": [
                        {"value": "course", "label": "Course"},
                        {"value": "organization", "label": "Organization"},
                        {"value": "department", "label": "Department"},
                        {"value": "project", "label": "Project"},
                        {"value": "group", "label": "Group"},
                    ],
                    "order": 2,
                    "showInList": True,
                },
            },
            {
                "key": "description",
                "type": "string",
                "required": False,
                "validations": {"maxLength": 500},
                "ui": {
                    "widget": "textarea",
                    "label": "Description",
                    "placeholder": "Describe this context...",
                    "rows": 3,
                    "order": 3,
                    "showInList": True,
                },
            },
            {
                "key": "metadata",
                "type": "json",
                "required": False,
                "ui": {
                    "widget": "json-editor",
                    "label": "Metadata",
                    "order": 10,
                    "showInList": False,
                },
            },
        ],
    },
    "event": {
        "label": "Event",
        "labelPlural": "Events",
        "icon": "📋",
        "color": "#8B5CF6",
        "description": "Audit trail event",
        "listView": {
            "defaultSort": "timestamp",
            "defaultColumns": ["action", "actorKey", "timestamp"],
        },
        "permissions": {
            "create": ["admin", "teacher", "student"],  # Todos pueden crear eventos
            "read": ["admin", "teacher"],
            "update": [],  # Events son immutable
            "delete": ["admin"],  # Solo admin puede borrar audit trail
        },
        "properties": [
            {
                "key": "action",
                "type": "string",
                "required": True,
                "validations": {"minLength": 2, "maxLength": 100},
                "ui": {
                    "widget": "text-input",
                    "label": "Action",
                    "placeholder": "e.g., user_login, entity_created",
                    "order": 1,
                    "showInList": True,
                    "searchable": True,
                },
            },
            {
                "key": "actorKey",
                "type": "string",
                "required": False,
                "ui": {
                    "widget": "text-input",
                    "label": "Actor Key",
                    "helpText": "Person who performed the action",
                    "order": 2,
                    "showInList": True,
                },
            },
            {
                "key": "targetType",
                "type": "string",
                "required": False,
                "ui": {
                    "widget": "text-input",
                    "label": "Target Type",
                    "helpText": "Type of entity affected",
                    "order": 3,
                    "showInList": False,
                },
            },
            {
                "key": "targetKey",
                "type": "string",
                "required": False,
                "ui": {
                    "widget": "text-input",
                    "label": "Target Key",
                    "order": 4,
                    "showInList": False,
                },
            },
            {
                "key": "correlationId",
                "type": "string",
                "required": False,
                "ui": {
                    "widget": "text-input",
                    "label": "Correlation ID",
                    "helpText": "For tracing related events",
                    "order": 5,
                    "showInList": False,
                },
            },
            {
                "key": "metadata",
                "type": "json",
                "required": False,
                "ui": {
                    "widget": "json-editor",
                    "label": "Event Data",
                    "order": 10,
                    "showInList": False,
                },
            },
        ],
    },
}


def create_entity_definition(session, tenant_key: str, entity_key: str, entity_def: dict):
    """Crea EntityDef + PropDef en Neo4j"""

    log.info(f"Creating EntityDef for '{entity_key}'...")

    # 1. Crear EntityDef
    query = """
    MATCH (t:Tenant {key: $tenant_key})
    MERGE (t)-[:DEFINES]->(e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
    SET e.label = $label,
        e.labelPlural = $label_plural,
        e.icon = $icon,
        e.color = $color,
        e.description = $description,
        e.listView = $list_view,
        e.permissions = $permissions,
        e.createdAt = coalesce(e.createdAt, datetime()),
        e.updatedAt = datetime()
    RETURN e
    """

    session.run(
        query,
        tenant_key=tenant_key,
        entity_key=entity_key,
        label=entity_def["label"],
        label_plural=entity_def["labelPlural"],
        icon=entity_def["icon"],
        color=entity_def["color"],
        description=entity_def["description"],
        list_view=json.dumps(entity_def["listView"]),
        permissions=json.dumps(entity_def["permissions"]),
    )

    log.info(f"  ✓ EntityDef '{entity_key}' created")

    # 2. Eliminar PropDef existentes (para re-crear)
    delete_query = """
    MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})-[r:HAS_PROP]->(p:PropDef)
    DELETE r, p
    """
    session.run(delete_query, tenant_key=tenant_key, entity_key=entity_key)

    # 3. Crear PropDef para cada propiedad
    for prop in entity_def["properties"]:
        prop_query = """
        MATCH (e:EntityDef {tenantKey: $tenant_key, key: $entity_key})
        CREATE (e)-[:HAS_PROP]->(p:PropDef {
            tenantKey: $tenant_key,
            entityKey: $entity_key,
            key: $prop_key,
            type: $type,
            required: $required,
            defaultValue: $default_value,
            validations: $validations,
            ui: $ui,
            createdAt: datetime()
        })
        """

        session.run(
            prop_query,
            tenant_key=tenant_key,
            entity_key=entity_key,
            prop_key=prop["key"],
            type=prop["type"],
            required=prop["required"],
            default_value=json.dumps(prop.get("defaultValue")) if "defaultValue" in prop else None,
            validations=json.dumps(prop.get("validations", {})),
            ui=json.dumps(prop["ui"]),
        )

    log.info(f"  ✓ {len(entity_def['properties'])} properties created")


def main():
    """Bootstrap core entities to meta-model"""
    try:
        settings = get_settings()

        log.info("Starting core entities bootstrap...")
        log.info("Target tenant: all tenants with SYSTEM flag")

        driver = get_driver()

        with driver.session(database=settings.neo4j_database) as session:
            # Obtener todos los tenants
            result = session.run("MATCH (t:Tenant) RETURN t.key as key")
            tenants = [record["key"] for record in result]

            if not tenants:
                log.warning("No tenants found. Creating demo tenant...")
                session.run(
                    """
                    MERGE (t:Tenant {key: 'edu_demo'})
                    SET t.name = 'Education Demo',
                        t.createdAt = coalesce(t.createdAt, datetime())
                """
                )
                tenants = ["edu_demo"]

            log.info(f"Found {len(tenants)} tenant(s): {', '.join(tenants)}")

            # Crear EntityDef para cada tenant (skip if already exists)
            for tenant_key in tenants:
                # Check if already bootstrapped for this tenant
                check_result = session.run(
                    "MATCH (e:EntityDef {tenantKey: $tenant_key, key: 'person'}) RETURN count(e) as count",
                    tenant_key=tenant_key,
                )
                already_exists = check_result.single()["count"] > 0

                if already_exists:
                    log.info(f"✓ Tenant '{tenant_key}' already bootstrapped (skipping)")
                    continue

                log.info(f"\n--- Bootstrapping tenant: {tenant_key} ---")

                for entity_key, entity_def in CORE_ENTITIES.items():
                    create_entity_definition(session, tenant_key, entity_key, entity_def)

                log.info(f"✓ Tenant '{tenant_key}' bootstrapped")

        log.info("\n" + "=" * 60)
        log.info("✅ Core entities bootstrap completed successfully!")
        log.info("=" * 60)
        log.info("\nYou can now use:")
        log.info("  - Legacy services: upsert_person(), upsert_context(), record_event()")
        log.info("  - Dynamic API: POST /api/{tenant}/person, POST /api/{tenant}/context")
        log.info("  - Schema API: GET /api/schema/{tenant}/person")
        log.info("\nBoth approaches work with the same data!")

    except Exception as e:
        log.error("bootstrap_failed", error=str(e), error_type=type(e).__name__)
        sys.exit(1)

    finally:
        close_driver()


if __name__ == "__main__":
    main()
