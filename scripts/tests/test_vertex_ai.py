#!/usr/bin/env python3
"""
Test script para verificar Vertex AI connection.

Uso:
    python scripts/test_vertex_ai.py
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


async def test_vertex_client():
    """Test el cliente de Vertex AI."""
    print("\n" + "=" * 70)
    print("  🧪 TEST: Vertex AI Client")
    print("=" * 70 + "\n")

    try:
        from apps.ai.services.vertex_ai_client import get_vertex_client

        client = get_vertex_client()

        # Check if available
        if not client.is_available():
            print("❌ Vertex AI client no disponible")
            print("   Verifica que VERTEX_AI_API_KEY esté configurado en .env\n")
            return False

        print("✅ Vertex AI client inicializado\n")

        # Test simple generation
        print("🧪 Test 1: Generación simple de texto")
        print("   Prompt: 'Di hola en 10 palabras'\n")

        response = await client.generate(
            prompt="Di hola en exactamente 10 palabras",
            temperature=0.7,
            max_tokens=100
        )

        print(f"   Respuesta: {response}\n")
        print("   ✅ Test 1 pasado\n")

        # Test JSON generation
        print("🧪 Test 2: Generación de JSON")
        print("   Extrayendo triples SPO de texto...\n")

        test_text = "Steve Jobs founded Apple in 1976. Apple released the iPhone in 2007."

        json_prompt = f"""Extract Subject-Predicate-Object triples from this text.
Return ONLY a JSON array:

TEXT: {test_text}

JSON:"""

        json_response = await client.generate_json(
            prompt=json_prompt,
            temperature=0.2
        )

        print(f"   JSON extraído: {json_response}\n")
        print("   ✅ Test 2 pasado\n")

        # Test knowledge extraction function
        print("🧪 Test 3: Función de conveniencia extract_knowledge")

        from apps.ai.services.vertex_ai_client import extract_knowledge

        triples = await extract_knowledge(test_text)

        print(f"   Triples extraídos: {len(triples)}")
        for i, triple in enumerate(triples[:5], 1):
            print(f"   {i}. {triple.get('subject')} → {triple.get('predicate')} → {triple.get('object')}")
        print()
        print("   ✅ Test 3 pasado\n")

        print("=" * 70)
        print("✅ TODOS LOS TESTS PASARON")
        print("=" * 70 + "\n")
        print("Vertex AI está funcionando correctamente!")
        print("Ahora puedes usar:")
        print("  • Chat interactivo: ./run_interactive.sh")
        print("  • Knowledge Graph: python3.12 examples/knowledge_graph_demo.py")
        print()

        return True

    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main function."""
    success = await test_vertex_client()
    return 0 if success else 1


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⏸️  Test interrumpido\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}\n")
        sys.exit(1)


