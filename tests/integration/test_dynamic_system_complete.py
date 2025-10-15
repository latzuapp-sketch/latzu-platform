"""
Integration tests for 100% Dynamic System.

Este archivo testea todo el sistema dinámico:
- CRUD completo para entidades
- Relaciones entre entidades
- Validaciones dinámicas
- Permisos dinámicos
- Multi-tenancy
"""

import pytest

from core.db.exceptions import ValidationError
from core.services.dynamic_entity import get_dynamic_entity_service
from core.services.dynamic_relationship import get_dynamic_relationship_service
from core.services.helpers import (
    create_context,
    create_link,
    create_person,
    create_tenant,
    record_event,
)
from core.services.meta_schema import get_meta_schema_service

# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture(scope="session")
def bootstrap_entities():
    """Bootstrap entities once for entire test session."""
    import subprocess
    import sys

    # Only run bootstrap once for all tests
    result = subprocess.run(
        [sys.executable, "scripts/bootstrap_core_entities.py"],
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        pytest.fail(f"Bootstrap failed: {result.stderr}")

    return True


@pytest.fixture
def setup_tenant(clean_db, bootstrap_entities):
    """Setup tenant - bootstrap already done at session level."""
    # clean_db ensures we have a clean test_tenant
    # bootstrap_entities ensures EntityDefs exist
    # Just yield the tenant key
    yield "edu_demo"


# ============================================================================
# TEST HELPERS (Type-Safe Wrappers)
# ============================================================================


@pytest.mark.integration
class TestHelpers:
    """Test helpers con type hints."""

    def test_create_person_helper(self, setup_tenant):
        """Test create_person() helper."""
        person = create_person(
            tenant_key="edu_demo",
            key="alice_helper",
            name="Alice via Helper",
            email="alice@example.com",
            phone="+1234567890",
            user_context={"role": "admin"},
        )

        assert person["key"] == "alice_helper"
        assert person["name"] == "Alice via Helper"
        assert person["email"] == "alice@example.com"
        assert "createdAt" in person

    def test_create_context_helper(self, setup_tenant):
        """Test create_context() helper."""
        context = create_context(
            tenant_key="edu_demo",
            key="math_101_helper",
            name="Math 101 via Helper",
            type="course",
            description="Test course",
            user_context={"role": "admin"},
        )

        assert context["key"] == "math_101_helper"
        assert context["name"] == "Math 101 via Helper"
        assert context["type"] == "course"

    def test_record_event_helper(self, setup_tenant):
        """Test record_event() helper."""
        event = record_event(
            tenant_key="edu_demo",
            action="user_login",
            actor_key="alice",
            metadata={"ip": "192.168.1.1"},
            user_context={"role": "admin"},
        )

        assert event["action"] == "user_login"
        assert event["actorKey"] == "alice"
        assert "timestamp" in event

    def test_create_link_helper(self, setup_tenant):
        """Test create_link() helper."""
        # Create entities
        create_person(
            tenant_key="edu_demo",
            key="bob_link",
            name="Bob",
            user_context={"role": "admin"},
        )
        create_context(
            tenant_key="edu_demo",
            key="cs_101_link",
            name="CS 101",
            type="course",
            user_context={"role": "admin"},
        )

        # Create link
        link = create_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="bob_link",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="cs_101_link",
            properties={"role": "student"},
        )

        assert link["type"] == "HAS_ROLE"
        assert link["role"] == "student"
        assert link["from"]["key"] == "bob_link"
        assert link["to"]["key"] == "cs_101_link"


# ============================================================================
# TEST CRUD DINÁMICO
# ============================================================================


@pytest.mark.integration
class TestDynamicCRUD:
    """Test CRUD completo usando sistema dinámico."""

    @pytest.mark.asyncio
    async def test_create_and_get(self, setup_tenant):
        """Test crear y obtener entidad."""
        service = get_dynamic_entity_service()

        # Create
        person = await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={
                "key": "test_person_1",
                "name": "Test Person 1",
                "email": "test1@example.com",
            },
            user_context={"role": "admin"},
        )

        assert person["key"] == "test_person_1"
        assert person["name"] == "Test Person 1"

        # Get
        retrieved = await service.get(
            tenant_key="edu_demo",
            entity_key="person",
            key="test_person_1",
            user_context={"role": "admin"},
        )

        assert retrieved["key"] == person["key"]
        assert retrieved["name"] == person["name"]

    @pytest.mark.asyncio
    async def test_list_entities(self, setup_tenant):
        """Test listar entidades."""
        service = get_dynamic_entity_service()

        # Create multiple
        for i in range(5):
            await service.create(
                tenant_key="edu_demo",
                entity_key="person",
                data={
                    "key": f"person_list_{i}",
                    "name": f"Person {i}",
                },
                user_context={"role": "admin"},
            )

        # List
        persons = await service.list(
            tenant_key="edu_demo",
            entity_key="person",
            limit=10,
        )

        assert len(persons) >= 5
        keys = [p["key"] for p in persons]
        assert "person_list_0" in keys

    @pytest.mark.asyncio
    async def test_update_entity(self, setup_tenant):
        """Test actualizar entidad."""
        service = get_dynamic_entity_service()

        # Create
        person = await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "person_update", "name": "Original Name"},
            user_context={"role": "admin"},
        )

        # Update
        updated = await service.update(
            tenant_key="edu_demo",
            entity_key="person",
            key="person_update",
            data={"name": "Updated Name"},
            user_context={"role": "admin"},
        )

        assert updated["name"] == "Updated Name"
        assert updated["updatedAt"] != person["createdAt"]

    @pytest.mark.asyncio
    async def test_delete_entity(self, setup_tenant):
        """Test eliminar entidad."""
        service = get_dynamic_entity_service()

        # Create
        await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "person_delete", "name": "To Delete"},
            user_context={"role": "admin"},
        )

        # Delete
        deleted = await service.delete(
            tenant_key="edu_demo",
            entity_key="person",
            key="person_delete",
            user_context={"role": "admin"},
        )

        assert deleted is True

        # Verify deleted
        retrieved = await service.get(
            tenant_key="edu_demo",
            entity_key="person",
            key="person_delete",
            user_context={"role": "admin"},
        )

        assert retrieved is None


# ============================================================================
# TEST RELACIONES DINÁMICAS
# ============================================================================


@pytest.mark.integration
class TestDynamicRelationships:
    """Test relaciones dinámicas."""

    @pytest.mark.asyncio
    async def test_create_relationship(self, setup_tenant):
        """Test crear relación."""
        service = get_dynamic_entity_service()
        rel_service = get_dynamic_relationship_service()

        # Create entities
        await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "teacher_1", "name": "Teacher One"},
            user_context={"role": "admin"},
        )
        await service.create(
            tenant_key="edu_demo",
            entity_key="context",
            data={"key": "course_1", "name": "Course One", "type": "course"},
            user_context={"role": "admin"},
        )

        # Create relationship
        link = await rel_service.create_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="teacher_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="course_1",
            properties={"role": "teacher", "since": "2025-01-01"},
        )

        assert link["type"] == "HAS_ROLE"
        assert link["role"] == "teacher"
        assert link["since"] == "2025-01-01"

    @pytest.mark.asyncio
    async def test_get_relationships(self, setup_tenant):
        """Test obtener relaciones."""
        service = get_dynamic_entity_service()
        rel_service = get_dynamic_relationship_service()

        # Setup
        await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "student_1", "name": "Student One"},
            user_context={"role": "admin"},
        )
        await service.create(
            tenant_key="edu_demo",
            entity_key="context",
            data={"key": "course_2", "name": "Course Two", "type": "course"},
            user_context={"role": "admin"},
        )
        await service.create(
            tenant_key="edu_demo",
            entity_key="context",
            data={"key": "course_3", "name": "Course Three", "type": "course"},
            user_context={"role": "admin"},
        )

        # Create multiple relationships
        await rel_service.create_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="student_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="course_2",
            properties={"role": "student"},
        )
        await rel_service.create_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="student_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="course_3",
            properties={"role": "student"},
        )

        # Get relationships
        rels = await rel_service.get_relationships(
            tenant_key="edu_demo",
            entity_key="person",
            key="student_1",
            direction="outgoing",
        )

        assert len(rels) == 2
        assert all(r["type"] == "HAS_ROLE" for r in rels)

    @pytest.mark.asyncio
    async def test_remove_relationship(self, setup_tenant):
        """Test eliminar relación."""
        service = get_dynamic_entity_service()
        rel_service = get_dynamic_relationship_service()

        # Setup
        await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "person_rel_1", "name": "Person"},
            user_context={"role": "admin"},
        )
        await service.create(
            tenant_key="edu_demo",
            entity_key="context",
            data={"key": "context_rel_1", "name": "Context", "type": "course"},
            user_context={"role": "admin"},
        )

        # Create relationship
        await rel_service.create_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="person_rel_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="context_rel_1",
        )

        # Remove relationship
        removed = await rel_service.remove_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="person_rel_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="context_rel_1",
        )

        assert removed is True

        # Try to remove again
        removed_again = await rel_service.remove_link(
            tenant_key="edu_demo",
            from_entity_key="person",
            from_key="person_rel_1",
            rel_type="HAS_ROLE",
            to_entity_key="context",
            to_key="context_rel_1",
        )

        assert removed_again is False

    @pytest.mark.asyncio
    async def test_get_related_entities(self, setup_tenant):
        """Test obtener entidades relacionadas."""
        service = get_dynamic_entity_service()
        rel_service = get_dynamic_relationship_service()

        # Setup
        await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": "teacher_2", "name": "Teacher Two"},
            user_context={"role": "admin"},
        )

        for i in range(3):
            await service.create(
                tenant_key="edu_demo",
                entity_key="context",
                data={"key": f"course_rel_{i}", "name": f"Course {i}", "type": "course"},
                user_context={"role": "admin"},
            )
            await rel_service.create_link(
                tenant_key="edu_demo",
                from_entity_key="person",
                from_key="teacher_2",
                rel_type="TEACHES",
                to_entity_key="context",
                to_key=f"course_rel_{i}",
            )

        # Get related entities
        courses = await rel_service.get_related_entities(
            tenant_key="edu_demo",
            entity_key="person",
            key="teacher_2",
            rel_type="TEACHES",
            direction="outgoing",
        )

        assert len(courses) == 3
        assert all("course_rel_" in c["key"] for c in courses)


# ============================================================================
# TEST VALIDACIONES DINÁMICAS
# ============================================================================


@pytest.mark.integration
class TestDynamicValidations:
    """Test validaciones dinámicas basadas en PropDef."""

    @pytest.mark.asyncio
    async def test_required_field_validation(self, setup_tenant):
        """Test validación de campos requeridos."""
        service = get_dynamic_entity_service()

        # Try to create without required field 'name'
        with pytest.raises(ValidationError) as exc_info:
            await service.create(
                tenant_key="edu_demo",
                entity_key="person",
                data={"key": "invalid_person"},  # Missing 'name'
                user_context={"role": "admin"},
            )

        assert "'name' is required" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_email_pattern_validation(self, setup_tenant):
        """Test validación de patrón de email."""
        service = get_dynamic_entity_service()

        # Try to create with invalid email
        with pytest.raises(ValidationError) as exc_info:
            await service.create(
                tenant_key="edu_demo",
                entity_key="person",
                data={
                    "key": "invalid_email",
                    "name": "Test",
                    "email": "not-an-email",  # Invalid format
                },
                user_context={"role": "admin"},
            )

        assert "email" in str(exc_info.value).lower() or "format" in str(exc_info.value).lower()

    @pytest.mark.asyncio
    async def test_type_validation(self, setup_tenant):
        """Test validación de tipos."""
        service = get_dynamic_entity_service()

        # name should be string, not integer
        with pytest.raises(ValidationError) as exc_info:
            await service.create(
                tenant_key="edu_demo",
                entity_key="person",
                data={
                    "key": "type_invalid",
                    "name": 12345,  # Should be string
                },
                user_context={"role": "admin"},
            )

        assert "type" in str(exc_info.value).lower() or "string" in str(exc_info.value).lower()


# ============================================================================
# TEST MULTI-TENANCY
# ============================================================================


@pytest.mark.integration
class TestMultiTenancy:
    """Test aislamiento multi-tenant."""

    @pytest.mark.asyncio
    async def test_tenant_isolation(self, clean_db):
        """Test que los tenants están aislados."""
        # Bootstrap para ambos tenants
        import subprocess
        import sys
        from uuid import uuid4

        subprocess.run([sys.executable, "scripts/bootstrap_core_entities.py"], timeout=60)

        # Crear segundo tenant
        create_tenant(
            tenant_key="tenant_b",
            name="Tenant B",
            description="Second tenant",
        )

        service = get_dynamic_entity_service()

        # Create person con misma key en ambos tenants (usar key único para evitar colisiones)
        unique_key = f"user_{str(uuid4())[:8]}"

        person_a = await service.create(
            tenant_key="edu_demo",
            entity_key="person",
            data={"key": unique_key, "name": "User A"},
            user_context={"role": "admin"},
        )

        person_b = await service.create(
            tenant_key="tenant_b",
            entity_key="person",
            data={"key": unique_key, "name": "User B"},
            user_context={"role": "admin"},
        )

        # Deben ser diferentes nodos
        assert person_a["name"] == "User A"
        assert person_b["name"] == "User B"
        assert person_a["tenantKey"] != person_b["tenantKey"]

        # Obtener de cada tenant
        retrieved_a = await service.get(
            tenant_key="edu_demo",
            entity_key="person",
            key=unique_key,
            user_context={"role": "admin"},
        )
        retrieved_b = await service.get(
            tenant_key="tenant_b",
            entity_key="person",
            key=unique_key,
            user_context={"role": "admin"},
        )

        assert retrieved_a["name"] == "User A"
        assert retrieved_b["name"] == "User B"


# ============================================================================
# TEST META-SCHEMA SERVICE
# ============================================================================


@pytest.mark.integration
class TestMetaSchemaService:
    """Test servicio de meta-schema."""

    def test_get_entity_schema(self, setup_tenant):
        """Test obtener schema de una entidad."""
        service = get_meta_schema_service()

        schema = service.get_entity_schema("edu_demo", "person")

        assert schema is not None
        assert schema["entity"]["key"] == "person"
        assert schema["entity"]["label"] == "Person"
        assert len(schema["properties"]) > 0

        # Verificar que tiene property 'name'
        prop_keys = [p["key"] for p in schema["properties"]]
        assert "name" in prop_keys

    def test_list_entities(self, setup_tenant):
        """Test listar todas las entidades de un tenant."""
        service = get_meta_schema_service()

        entities = service.list_entities("edu_demo")

        assert len(entities) > 0
        entity_keys = [e["key"] for e in entities]
        assert "person" in entity_keys
        assert "context" in entity_keys
        assert "event" in entity_keys
