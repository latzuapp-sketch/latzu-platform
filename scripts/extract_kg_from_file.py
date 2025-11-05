#!/usr/bin/env python3
"""
Extraer Knowledge Graph desde un archivo.

Uso:
    python scripts/extract_kg_from_file.py archivo.txt
    python scripts/extract_kg_from_file.py documento.pdf
    python scripts/extract_kg_from_file.py crimen_castigo.txt --chunk-size 600
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.models.knowledge_graph import ExtractionConfig
from apps.ai.services.knowledge_extraction import KnowledgeExtractionService
from shared.logging import get_logger

logger = get_logger(__name__)


async def extract_kg_from_file(
    file_path: str,
    tenant_id: str = "demo",
    chunk_size: int = 500,
    overlap: int = 50,
    enable_standardization: bool = True,
    enable_inference: bool = True,
    auto_confirm: bool = False,
):
    """Extraer knowledge graph desde un archivo."""

    # Verificar que el archivo existe
    file_path_obj = Path(file_path)
    if not file_path_obj.exists():
        print(f"❌ Error: Archivo no encontrado: {file_path}")
        return None

    print("\n" + "=" * 70)
    print(f"  🧠 EXTRAYENDO KNOWLEDGE GRAPH")
    print("=" * 70 + "\n")

    # Leer contenido
    print(f"📄 Archivo: {file_path_obj.name}")
    print(f"📁 Ruta: {file_path_obj.absolute()}")

    try:
        if file_path.endswith('.pdf'):
            # TODO: Implementar lectura PDF
            print("❌ Soporte PDF próximamente. Usa archivos .txt por ahora.")
            return None
        else:
            # Leer archivo de texto
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
    except Exception as e:
        print(f"❌ Error leyendo archivo: {e}")
        return None

    # Estadísticas del archivo
    word_count = len(text.split())
    char_count = len(text)

    print(f"📊 Tamaño: {word_count:,} palabras, {char_count:,} caracteres")
    print()

    # Configuración
    config = ExtractionConfig(
        chunk_size=chunk_size,
        overlap=overlap,
        enable_standardization=enable_standardization,
        enable_inference=enable_inference,
        temperature=0.2,
    )

    print("⚙️  Configuración:")
    print(f"  • Chunk size: {config.chunk_size} palabras")
    print(f"  • Overlap: {config.overlap} palabras")
    print(f"  • Estandarización: {'Sí' if config.enable_standardization else 'No'}")
    print(f"  • Inferencia: {'Sí' if config.enable_inference else 'No'}")
    print()

    # Estimar tiempo
    num_chunks = max(1, (word_count // chunk_size))
    estimated_time = num_chunks * 3  # ~3 segundos por chunk con Vertex AI
    print(f"⏱️  Chunks estimados: {num_chunks}")
    print(f"⏱️  Tiempo estimado: ~{estimated_time} segundos ({estimated_time//60} min {estimated_time%60} seg)")
    print()

    # Confirmación para archivos grandes
    if word_count > 5000 and not auto_confirm:
        try:
            response = input(f"⚠️  Este es un archivo grande ({word_count:,} palabras). ¿Continuar? (s/n): ")
            if response.lower() not in ['s', 'si', 'yes', 'y']:
                print("\n❌ Cancelado por el usuario\n")
                return None
            print()
        except EOFError:
            print("⚠️  No hay input disponible. Use --yes para confirmar automáticamente.")
            print("   Cancelando...")
            return None
    elif word_count > 5000:
        print(f"⚠️  Archivo grande ({word_count:,} palabras). Procesando automáticamente...")
        print()

    print("🚀 Iniciando extracción de conocimiento...")
    print("   (Esto puede tomar varios minutos para archivos grandes)")
    print("\n" + "=" * 70 + "\n")

    # Crear servicio y extraer
    service = KnowledgeExtractionService()

    try:
        graph = await service.extract_from_text(
            text=text,
            tenant_id=tenant_id,
            title=file_path_obj.stem,  # Nombre del archivo sin extensión
            config=config,
        )

        # Mostrar resultados
        print("\n" + "=" * 70)
        print("✅ EXTRACCIÓN COMPLETADA")
        print("=" * 70 + "\n")

        print("📊 Estadísticas del Grafo:")
        print(f"  • Graph ID: {graph.graph_id}")
        print(f"  • Título: {graph.title}")

        # Check graph type and display appropriate stats
        if hasattr(graph, 'characters'):
            # NarrativeGraph
            print(f"  • Tipo: NARRATIVA (Historia/Novela)")
            print(f"  • Personajes: {len(graph.characters)}")
            print(f"  • Eventos (timeline): {len(graph.timeline)}")
            print(f"  • Lugares: {len(graph.locations)}")
            print(f"  • Temas: {len(graph.themes)}")
            print(f"  • Relaciones: {len(graph.relationships)}")
        elif hasattr(graph, 'principles'):
            # InformativeBookGraph
            print(f"  • Tipo: LIBRO INFORMATIVO (Estratégico/Educativo)")
            print(f"  • Capítulos: {graph.total_chapters}")
            print(f"  • Principios: {graph.total_principles}")
            print(f"  • Clusters conceptuales: {len(graph.concept_clusters)}")
            print(f"  • Dificultad promedio: {graph.average_difficulty:.1f}/10")
            print(f"  • Estructura: {graph.structure_type}")
        elif hasattr(graph, 'num_nodes'):
            # Standard KnowledgeGraph
            print(f"  • Tipo: CONOCIMIENTO GENERAL")
            print(f"  • Nodos (entidades): {graph.num_nodes}")
            print(f"  • Edges (relaciones): {graph.num_edges}")
            print(f"  • Relaciones inferidas: {graph.num_inferred}")
            print(f"  • Relaciones extraídas: {graph.num_edges - graph.num_inferred}")
        else:
            # Unknown type
            print(f"  • Tipo: {type(graph).__name__}")
            print(f"  • Graph ID: {graph.graph_id}")
        print()

        # Show detailed extraction info
        logger.info(f"\n📋 Extraction completed successfully")
        logger.info(f"   Graph type: {type(graph).__name__}")

        # Mostrar contenido según tipo
        if hasattr(graph, 'principles'):
            # InformativeBookGraph - mostrar principios
            if graph.principles:
                print(f"\n📚 Principios Extraídos (mostrando primeros 15 de {len(graph.principles)}):")
                for i, principle in enumerate(graph.principles[:15], 1):
                    print(f"  {i:2d}. {principle.title}")
                    if principle.core_idea:
                        print(f"      Esencia: {principle.core_idea[:80]}...")
                    print(f"      Dificultad: {principle.difficulty}/10, Accionabilidad: {principle.actionability}/10")
                    if principle.applies_to:
                        contexts = [ctx.value if hasattr(ctx, 'value') else str(ctx) for ctx in principle.applies_to[:3]]
                        print(f"      Aplica a: {', '.join(contexts)}")
                print()

            if graph.concept_clusters:
                print(f"🎯 Clusters Conceptuales ({len(graph.concept_clusters)}):")
                for i, cluster in enumerate(graph.concept_clusters, 1):
                    print(f"  {i}. {cluster.name} ({len(cluster.concepts_included)} conceptos)")
                print()

        elif hasattr(graph, 'characters'):
            # NarrativeGraph
            if graph.characters:
                print("👥 Personajes Principales:")
                for i, char in enumerate(graph.characters[:10], 1):
                    role_emoji = "⭐" if char.role == "protagonist" else "🎭" if char.role == "antagonist" else "👤"
                    print(f"  {i:2d}. {role_emoji} {char.name.title()}")
                    if char.role:
                        print(f"      Rol: {char.role}")
                    if char.description:
                        desc = char.description[:80] + "..." if len(char.description) > 80 else char.description
                        print(f"      {desc}")
                print()

            if graph.timeline:
                print(f"⏱️  Timeline de Eventos (mostrando primeros 15 de {len(graph.timeline)}):")
                for i, event in enumerate(graph.timeline[:15], 1):
                    importance_stars = "⭐" * min(event.importance, 5)
                    print(f"  {i:2d}. [{event.timestamp}] {event.title}")
                    if event.description:
                        desc = event.description[:70] + "..." if len(event.description) > 70 else event.description
                        print(f"      {desc}")
                    if event.entities_involved:
                        print(f"      Personajes: {', '.join(event.entities_involved[:5])}")
                    print(f"      Importancia: {importance_stars}")
                print()

            if graph.locations:
                print(f"📍 Lugares ({len(graph.locations)}):")
                for i, loc in enumerate(graph.locations[:10], 1):
                    print(f"  {i:2d}. {loc.title()}")
                print()

            if graph.themes:
                print(f"🎭 Temas Principales ({len(graph.themes)}):")
                for i, theme in enumerate(graph.themes, 1):
                    print(f"  {i:2d}. {theme.title()}")
                print()

        elif hasattr(graph, 'entities') and graph.entities:
            # Standard KnowledgeGraph
            print("🔍 Top 15 Entidades:")
            for i, entity in enumerate(graph.entities[:15], 1):
                print(f"  {i:2d}. {entity.name}")
            print()

        # Show triples if it's a standard KnowledgeGraph
        if hasattr(graph, 'triples') and graph.triples:
                extracted = [t for t in graph.triples if not t.inferred][:20]
                print(f"🔗 Relaciones Extraídas (mostrando {len(extracted)}):")
                for i, triple in enumerate(extracted, 1):
                    print(f"  {i:2d}. {triple.subject} → {triple.predicate} → {triple.object}")
                print()

                inferred = [t for t in graph.triples if t.inferred][:15]
                if inferred:
                    print(f"💡 Relaciones Inferidas (mostrando {len(inferred)}):")
                    for i, triple in enumerate(inferred, 1):
                        print(f"  {i:2d}. {triple.subject} → {triple.predicate} → {triple.object}")
                    print()

        # Información de Neo4j
        print("=" * 70)
        print("💾 ALMACENADO EN NEO4J")
        print("=" * 70 + "\n")

        print("El grafo está guardado en Neo4j. Para explorarlo:\n")

        print("1. Abre Neo4j Browser: http://localhost:7474\n")

        print("2. Queries útiles:\n")

        # Different queries for narrative vs standard
        if hasattr(graph, 'characters'):
            # Narrative-specific queries
            print("   # Ver timeline cronológico")
            print(f"   MATCH (n:NarrativeGraph {{graph_id: '{graph.graph_id}'}})")
            print("   -[:HAS_EVENT]->(e:TimelineEvent)")
            print("   RETURN e.sequence_number, e.title, e.description, e.importance")
            print("   ORDER BY e.sequence_number\n")

            print("   # Ver personajes y sus roles")
            print(f"   MATCH (n:NarrativeGraph {{graph_id: '{graph.graph_id}'}})")
            print("   -[:HAS_CHARACTER]->(c:Character)")
            print("   RETURN c.name, c.role, c.description")
            print("   ORDER BY c.role\n")

            print("   # Red de relaciones entre personajes")
            print("   MATCH (c1:Character)-[r:RELATES_TO]->(c2:Character)")
            print(f"   WHERE c1.graph_id = '{graph.graph_id}'")
            print("   RETURN c1.name, r.relation, c2.name\n")

            print("   # Personajes en eventos importantes")
            print("   MATCH (c:Character)-[:INVOLVED_IN]->(e:TimelineEvent)")
            print(f"   WHERE e.graph_id = '{graph.graph_id}' AND e.importance >= 7")
            print("   RETURN c.name, collect(e.title) as eventos")
            print("   ORDER BY size(eventos) DESC\n")
        else:
            # Standard knowledge graph queries
            print("   # Ver grafo completo")
            print(f"   MATCH (g:KnowledgeGraph {{graph_id: '{graph.graph_id}'}})")
            print("   -[:HAS_ENTITY]->(e:KGEntity)")
            print("   RETURN g, e LIMIT 100\n")

            print("   # Ver relaciones")
            print(f"   MATCH (s:KGEntity {{graph_id: '{graph.graph_id}'}})")
            print("   -[r:RELATES_TO]->(o:KGEntity)")
            print("   RETURN s.name, r.predicate, o.name, r.inferred")
            print("   LIMIT 50\n")

            print("   # Entidades más conectadas (hubs)")
            print(f"   MATCH (e:KGEntity {{graph_id: '{graph.graph_id}'}})")
            print("   WITH e, size((e)-[:RELATES_TO]-()) as connections")
            print("   WHERE connections > 0")
            print("   RETURN e.name, connections")
            print("   ORDER BY connections DESC")
            print("   LIMIT 20\n")

        print("=" * 70)
        print("🎯 PRÓXIMOS PASOS")
        print("=" * 70 + "\n")

        print("1. Explora el grafo en Neo4j Browser")
        print("2. Usa el graph_id para queries RAG")
        print("3. Visualiza relaciones y comunidades")
        print()
        print(f"Graph ID para referencia: {graph.graph_id}")
        print()

        return graph

    except Exception as e:
        print(f"\n❌ Error durante la extracción: {e}\n")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Extraer Knowledge Graph desde un archivo usando IA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python scripts/extract_kg_from_file.py documento.txt
  python scripts/extract_kg_from_file.py crimen_castigo.txt --chunk-size 600
  python scripts/extract_kg_from_file.py research.pdf --no-inference
  python scripts/extract_kg_from_file.py data.txt --tenant mi-tenant

Notas:
  - Archivos grandes (>10,000 palabras) pueden tomar varios minutos
  - El sistema usa Vertex AI (Gemini) para extracción
  - Los resultados se guardan en Neo4j automáticamente
        """
    )

    parser.add_argument(
        "file",
        help="Archivo a procesar (.txt o .pdf)"
    )

    parser.add_argument(
        "--tenant",
        default="demo",
        help="Tenant ID (default: demo)"
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Tamaño de chunks en palabras (default: 500)"
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=50,
        help="Overlap entre chunks en palabras (default: 50)"
    )

    parser.add_argument(
        "--no-standardization",
        action="store_true",
        help="Deshabilitar estandarización de entidades"
    )

    parser.add_argument(
        "--no-inference",
        action="store_true",
        help="Deshabilitar inferencia de relaciones"
    )

    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Confirmar automáticamente (no pedir confirmación para archivos grandes)"
    )

    args = parser.parse_args()

    # Run extraction
    try:
        graph = asyncio.run(extract_kg_from_file(
            file_path=args.file,
            tenant_id=args.tenant,
            chunk_size=args.chunk_size,
            overlap=args.overlap,
            enable_standardization=not args.no_standardization,
            enable_inference=not args.no_inference,
            auto_confirm=args.yes,
        ))

        if graph:
            sys.exit(0)
        else:
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⏸️  Extracción cancelada por el usuario\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

