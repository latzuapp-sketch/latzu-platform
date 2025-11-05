#!/usr/bin/env python3
"""
Demo de Knowledge Graph Extraction

Este ejemplo muestra cómo extraer un grafo de conocimiento
desde texto usando LLMs y guardarlo en Neo4j.

Uso:
    python examples/knowledge_graph_demo.py
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.models.knowledge_graph import ExtractionConfig
from apps.ai.services.knowledge_extraction import KnowledgeExtractionService


# Texto de ejemplo sobre historia de la IA
SAMPLE_TEXT = """
Alan Turing, un matemático británico, propuso el famoso Test de Turing en 1950
para determinar si una máquina puede exhibir comportamiento inteligente. Turing
trabajó en el desciframiento de códigos durante la Segunda Guerra Mundial en
Bletchley Park, donde desarrolló métodos que fueron precursores de la computación
moderna.

John McCarthy acuñó el término "Inteligencia Artificial" en 1956 durante la
Conferencia de Dartmouth. McCarthy, junto con Marvin Minsky, fundaron el MIT
AI Lab en 1959, que se convirtió en uno de los centros de investigación más
importantes en inteligencia artificial.

El perceptrón, desarrollado por Frank Rosenblatt en 1958, fue una de las primeras
redes neuronales artificiales. Este trabajo sentó las bases para el aprendizaje
automático moderno y el deep learning que conocemos hoy.

En los años 1980, los sistemas expertos se popularizaron en la industria. Estos
sistemas utilizaban reglas lógicas para emular la toma de decisiones de expertos
humanos en dominios específicos como medicina y diagnóstico de fallas.

Geoffrey Hinton, Yann LeCun y Yoshua Bengio son considerados los padres del
deep learning moderno. Sus investigaciones en redes neuronales profundas desde
los años 1980 y 1990 revolucionaron el campo cuando se combinaron con el poder
computacional del siglo XXI.

En 2012, AlexNet, una red neuronal convolucional profunda desarrollada por
Alex Krizhevsky, Ilya Sutskever y Geoffrey Hinton, ganó el concurso ImageNet
con un margen significativo. Este evento marcó el inicio de la era moderna del
deep learning.

Google DeepMind desarrolló AlphaGo, que en 2016 derrotó al campeón mundial de Go,
Lee Sedol. Este logro demostró que la IA podía dominar juegos extremadamente
complejos que requieren intuición y creatividad.

Los transformers, introducidos por el equipo de Google en 2017 con el paper
"Attention is All You Need", revolucionaron el procesamiento del lenguaje natural.
Esta arquitectura llevó al desarrollo de modelos como GPT, BERT y otros LLMs
modernos.

OpenAI lanzó ChatGPT en noviembre de 2022, democratizando el acceso a modelos
de lenguaje grandes. ChatGPT, basado en la arquitectura GPT, puede mantener
conversaciones coherentes y realizar una amplia variedad de tareas de lenguaje.
"""


async def main():
    """Ejecutar demo de knowledge graph extraction."""
    print("\n" + "=" * 70)
    print("  🧠 KNOWLEDGE GRAPH EXTRACTION - DEMO")
    print("=" * 70 + "\n")

    # Crear servicio
    service = KnowledgeExtractionService()

    # Configuración
    config = ExtractionConfig(
        chunk_size=300,  # Chunks más pequeños para este ejemplo
        overlap=30,
        enable_standardization=True,
        enable_inference=True,
        temperature=0.2,
    )

    print("📝 Texto de entrada: Historia de la Inteligencia Artificial")
    print(f"📊 Longitud: {len(SAMPLE_TEXT.split())} palabras\n")

    print("⚙️  Configuración:")
    print(f"  • Chunk size: {config.chunk_size} palabras")
    print(f"  • Overlap: {config.overlap} palabras")
    print(f"  • Estandarización: {config.enable_standardization}")
    print(f"  • Inferencia: {config.enable_inference}\n")

    print("🚀 Iniciando extracción de conocimiento...\n")
    print("=" * 70)

    try:
        # Extraer knowledge graph
        graph = await service.extract_from_text(
            text=SAMPLE_TEXT,
            tenant_id="demo",
            title="Historia de la Inteligencia Artificial",
            config=config,
        )

        print("\n" + "=" * 70)
        print("✅ EXTRACCIÓN COMPLETADA")
        print("=" * 70 + "\n")

        # Mostrar estadísticas
        print("📊 Estadísticas del Grafo de Conocimiento:")
        print(f"  • Graph ID: {graph.graph_id}")
        print(f"  • Título: {graph.title}")
        print(f"  • Nodos (entidades): {graph.num_nodes}")
        print(f"  • Edges (relaciones): {graph.num_edges}")
        print(f"  • Relaciones inferidas: {graph.num_inferred}")
        print(f"  • Relaciones extraídas: {graph.num_edges - graph.num_inferred}")
        print()

        # Mostrar algunas entidades
        print("🔍 Entidades Principales (primeras 10):")
        for i, entity in enumerate(graph.entities[:10], 1):
            print(f"  {i}. {entity.name}")
        print()

        # Mostrar algunos triples
        print("🔗 Relaciones Extraídas (primeras 15):")
        extracted = [t for t in graph.triples if not t.inferred][:15]
        for i, triple in enumerate(extracted, 1):
            print(f"  {i}. {triple.subject} → {triple.predicate} → {triple.object}")
        print()

        # Mostrar algunos triples inferidos
        inferred = [t for t in graph.triples if t.inferred][:10]
        if inferred:
            print("💡 Relaciones Inferidas (primeras 10):")
            for i, triple in enumerate(inferred, 1):
                print(f"  {i}. {triple.subject} → {triple.predicate} → {triple.object}")
            print()

        # Información sobre Neo4j
        print("=" * 70)
        print("💾 ALMACENAMIENTO EN NEO4J")
        print("=" * 70 + "\n")

        print("El grafo ha sido guardado en Neo4j. Para visualizarlo:")
        print()
        print("1. Abre Neo4j Browser: http://localhost:7474")
        print()
        print("2. Ejecuta estas queries:")
        print()
        print("   # Ver el grafo completo")
        print(f"   MATCH (g:KnowledgeGraph {{graph_id: '{graph.graph_id}'}})")
        print("   OPTIONAL MATCH (g)-[:HAS_ENTITY]->(e)")
        print("   RETURN g, e")
        print()
        print("   # Ver relaciones")
        print(f"   MATCH (s:KGEntity {{graph_id: '{graph.graph_id}'}})")
        print("   -[r:RELATES_TO]->(o)")
        print("   RETURN s.name, r.predicate, o.name, r.inferred")
        print("   LIMIT 25")
        print()
        print("   # Ver entidades más conectadas")
        print(f"   MATCH (e:KGEntity {{graph_id: '{graph.graph_id}'}})")
        print("   WITH e, size((e)-[:RELATES_TO]-()) as connections")
        print("   ORDER BY connections DESC")
        print("   RETURN e.name, connections")
        print("   LIMIT 10")
        print()

        print("=" * 70)
        print("🎯 PRÓXIMOS PASOS")
        print("=" * 70 + "\n")
        print("1. Visualizar el grafo en Neo4j Browser")
        print("2. Usar el grafo para RAG (Retrieval Augmented Generation)")
        print("3. Hacer queries en lenguaje natural sobre el contenido")
        print("4. Subir tus propios documentos/PDFs")
        print()
        print("Ejemplo de uso via API:")
        print()
        print("  curl -X POST http://localhost:8000/ai/knowledge-graph/extract/file \\")
        print("    -F 'tenant_id=demo' \\")
        print("    -F 'title=Mi Documento' \\")
        print("    -F 'file=@documento.pdf'")
        print()

    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⏸️  Demo interrumpido\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error fatal: {e}\n")
        sys.exit(1)

