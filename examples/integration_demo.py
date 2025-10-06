#!/usr/bin/env python3
"""
Demo de Integración - Sistema 100% Dinámico
Demuestra el uso completo del sistema data-driven con Neo4j.
"""

from packages.core.services import (
    create_context,
    create_person,
    get_dynamic_entity_service,
    get_dynamic_relationship_service,
    record_event,
)
from packages.shared.logging import get_logger, setup_logging

setup_logging()
log = get_logger(__name__)


def demo_type_safe_helpers():
    """Demo 1: Usar helpers con type hints."""
    log.info("=" * 70)
    log.info("DEMO 1: Type-Safe Helpers (Recommended)")
    log.info("=" * 70)

    # Person
    log.info("\n1. Creating Person with type-safe helper...")
    person = create_person(
        tenant_key="edu_demo",
        key="alice",
        name="Alice Smith",
        email="alice@example.com",
        phone="+1234567890",
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Person: {person['key']} - {person['name']}")

    # Context
    log.info("\n2. Creating Context with type-safe helper...")
    context = create_context(
        tenant_key="edu_demo",
        key="math_101",
        name="Mathematics 101",
        type="course",
        description="Intro to Algebra",
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Context: {context['key']} - {context['name']}")

    # Event
    log.info("\n3. Recording Event with type-safe helper...")
    event = record_event(
        tenant_key="edu_demo",
        action="user_login",
        actor_key="alice",
        context_key="math_101",
        metadata={"ip": "192.168.1.1", "device": "laptop"},
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Event: {event['action']} by {event.get('actorKey')}")


def demo_dynamic_crud():
    """Demo 2: CRUD genérico para cualquier entidad."""
    log.info("\n" + "=" * 70)
    log.info("DEMO 2: Dynamic CRUD (Generic)")
    log.info("=" * 70)

    service = get_dynamic_entity_service()

    # Create
    log.info("\n1. Create Person...")
    person = service.create(
        tenant_key="edu_demo",
        entity_key="person",
        data={
            "key": "bob",
            "name": "Bob Johnson",
            "email": "bob@example.com",
        },
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Created: {person['key']} - {person['name']}")

    # Read
    log.info("\n2. Get Person...")
    retrieved = service.get(
        tenant_key="edu_demo",
        entity_key="person",
        key="bob",
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Retrieved: {retrieved['name']}")

    # Update
    log.info("\n3. Update Person...")
    updated = service.update(
        tenant_key="edu_demo",
        entity_key="person",
        key="bob",
        data={"name": "Robert Johnson"},
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Updated: {updated['name']}")

    # List
    log.info("\n4. List Persons...")
    persons = service.list(
        tenant_key="edu_demo",
        entity_key="person",
        limit=10,
        user_context={"role": "admin"},
    )
    log.info(f"   ✓ Found {len(persons)} persons")
    for p in persons:
        log.info(f"      - {p['key']}: {p['name']}")


def demo_relationships():
    """Demo 3: Relaciones dinámicas."""
    log.info("\n" + "=" * 70)
    log.info("DEMO 3: Dynamic Relationships")
    log.info("=" * 70)

    rel_service = get_dynamic_relationship_service()

    # Create relationship
    log.info("\n1. Create relationship (Alice HAS_ROLE in Math 101)...")
    link = rel_service.create_link(
        tenant_key="edu_demo",
        from_entity_key="person",
        from_key="alice",
        rel_type="HAS_ROLE",
        to_entity_key="context",
        to_key="math_101",
        properties={"role": "teacher", "startDate": "2024-01-01"},
    )
    log.info(f"   ✓ Link created: {link['fromKey']} -> {link['toKey']}")

    # Get relationships
    log.info("\n2. Get Alice's relationships...")
    rels = rel_service.get_relationships(
        tenant_key="edu_demo",
        entity_key="person",
        key="alice",
        direction="outgoing",
    )
    log.info(f"   ✓ Found {len(rels)} relationships")
    for r in rels:
        log.info(f"      - {r['type']}: {r.get('role', 'N/A')}")

    # Get related entities
    log.info("\n3. Get contexts where Alice has a role...")
    contexts = rel_service.get_related_entities(
        tenant_key="edu_demo",
        entity_key="person",
        key="alice",
        rel_type="HAS_ROLE",
        direction="outgoing",
    )
    log.info(f"   ✓ Found {len(contexts)} contexts")
    for c in contexts:
        log.info(f"      - {c['key']}: {c['name']}")


def demo_custom_entity():
    """Demo 4: Crear entidad custom completamente nueva."""
    log.info("\n" + "=" * 70)
    log.info("DEMO 4: Custom Entity (AI-Created)")
    log.info("=" * 70)

    # Primero, el AI habría creado el schema en Neo4j con Cypher:
    log.info(
        """
    \n1. AI would create schema in Neo4j:

    MATCH (t:Tenant {key: 'edu_demo'})
    CREATE (t)-[:DEFINES]->(e:EntityDef {
      tenantKey: 'edu_demo',
      key: 'assignment',
      label: 'Assignment',
      icon: '📝'
    })
    CREATE (e)-[:HAS_PROP]->(:PropDef {
      tenantKey: 'edu_demo',
      entityKey: 'assignment',
      key: 'title',
      type: 'string',
      required: true
    })
    CREATE (e)-[:HAS_PROP]->(:PropDef {
      tenantKey: 'edu_demo',
      entityKey: 'assignment',
      key: 'maxScore',
      type: 'integer'
    })
    """
    )

    # Ahora el backend ya funciona automáticamente:
    log.info("\n2. Backend now works automatically...")

    service = get_dynamic_entity_service()

    try:
        assignment = service.create(
            tenant_key="edu_demo",
            entity_key="assignment",
            data={
                "key": "hw_001",
                "title": "Homework 1: Linear Equations",
                "maxScore": 100,
            },
            user_context={"role": "admin"},
        )
        log.info(f"   ✓ Assignment created: {assignment['title']}")
    except Exception as e:
        log.warning(f"   ⚠ Assignment entity not found (run schema creation first): {e}")


def demo_validation_and_permissions():
    """Demo 5: Validaciones y permisos automáticos."""
    log.info("\n" + "=" * 70)
    log.info("DEMO 5: Validation & Permissions")
    log.info("=" * 70)

    service = get_dynamic_entity_service()

    # Validation success
    log.info("\n1. Valid data (should succeed)...")
    try:
        person = service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={
                "key": "charlie",
                "name": "Charlie Brown",
                "email": "charlie@example.com",
            },
            user_context={"role": "admin"},
        )
        log.info(f"   ✓ Valid: {person['key']}")
    except Exception as e:
        log.error(f"   ✗ Failed: {e}")

    # Validation fail - missing required field
    log.info("\n2. Invalid data - missing required 'name' (should fail)...")
    try:
        person = service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={
                "key": "dave",
                "email": "dave@example.com",
                # name is required
            },
            user_context={"role": "admin"},
        )
        log.warning("   ⚠ Should have failed but didn't")
    except Exception as e:
        log.info(f"   ✓ Validation blocked: {str(e)[:80]}")

    # Permission test
    log.info("\n3. Permission test - student tries to create (may fail)...")
    try:
        person = service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={
                "key": "eve",
                "name": "Eve Anderson",
                "email": "eve@example.com",
            },
            user_context={"role": "student"},  # Lower privilege
        )
        log.info(f"   ✓ Allowed: {person['key']}")
    except Exception as e:
        log.info(f"   ✓ Permission blocked: {str(e)[:80]}")


def demo_complete_workflow():
    """Demo 6: Workflow completo - de schema a datos."""
    log.info("\n" + "=" * 70)
    log.info("DEMO 6: Complete Workflow")
    log.info("=" * 70)

    log.info(
        """
    \nComplete Data-Driven Flow:

    1. AI Agent receives: "Need to track student grades"

    2. AI writes to Neo4j:
       CREATE (e:EntityDef {key: 'grade', label: 'Grade'})
       CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'score', type: 'integer'})
       CREATE (e)-[:HAS_PROP]->(:PropDef {key: 'feedback', type: 'string'})

    3. Backend reads schema automatically

    4. API endpoints work:
       POST /api/edu_demo/grade
       GET  /api/edu_demo/grade/{key}

    5. Frontend renders forms automatically

    6. Zero code deployment needed!
    """
    )


def main():
    """Ejecutar todos los demos."""
    log.info("\n" + "=" * 70)
    log.info("🚀 LATZU PLATFORM - Integration Demo")
    log.info("100% Data-Driven System")
    log.info("=" * 70)

    try:
        # Demos básicos
        demo_type_safe_helpers()
        demo_dynamic_crud()
        demo_relationships()

        # Demos avanzados
        demo_custom_entity()
        demo_validation_and_permissions()
        demo_complete_workflow()

        log.info("\n" + "=" * 70)
        log.info("✅ All demos completed successfully!")
        log.info("=" * 70)

    except Exception as e:
        log.error(f"\n❌ Demo failed: {e}")
        raise


if __name__ == "__main__":
    # Asegurar que bootstrap se ejecutó
    print("\n⚠️  Make sure you ran:")
    print("   make migrate")
    print("   poetry run python scripts/bootstrap_core_entities.py\n")

    main()
