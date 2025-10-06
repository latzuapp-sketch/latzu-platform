"""
Domain models package.

NOTA: Los modelos Pydantic legacy han sido eliminados.
El sistema ahora es 100% dinámico - el schema vive en Neo4j.

Para type hints, usa TypedDict o los helpers en dynamic_entity:
- create_person()
- create_context()
- record_event()

Ver: packages/core/services/dynamic_entity.py
"""

# Mantener __all__ vacío para evitar errores en imports existentes
__all__ = []
