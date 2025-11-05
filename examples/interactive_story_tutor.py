#!/usr/bin/env python3
"""
Interactive Story Tutor - Explora historias de forma interactiva.

Un tutor literario que usa el knowledge graph para ayudarte a entender
la historia, con opciones personalizadas y explicaciones adaptadas.

Uso:
    python examples/interactive_story_tutor.py [graph_id]
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.services.story_explorer import StoryExplorerService
from apps.ai.services.vertex_ai_client import get_vertex_client


class InteractiveStoryTutor:
    """Tutor interactivo de historias."""

    def __init__(self, graph_id: str):
        self.graph_id = graph_id
        self.explorer = StoryExplorerService()
        self.vertex_client = get_vertex_client()
        self.current_mode = None
        self.current_character = None

    def show_header(self, title: str):
        """Mostrar header bonito."""
        print("\n" + "═" * 70)
        print(f"  📚 {title}")
        print("═" * 70 + "\n")

    async def start(self):
        """Iniciar experiencia interactiva."""
        self.show_header("TUTOR LITERARIO INTERACTIVO")

        print("¡Bienvenido! Soy tu tutor literario personal.")
        print("Voy a ayudarte a entender esta historia de forma interactiva.\n")

        # Obtener overview
        overview = await self.explorer.get_story_overview(self.graph_id)

        if not overview:
            print("❌ No encontré la historia. Verifica el graph_id.\n")
            return

        print(f"📖 Historia: {overview.get('titulo', 'Desconocida')}")
        print(f"👥 Personajes: {overview.get('num_personajes', 0)}")
        print(f"📝 Eventos: {overview.get('num_eventos', 0)}")

        if overview.get('temas'):
            print(f"🎭 Temas: {', '.join(overview['temas'][:3])}")
        print()

        # Menú principal
        await self.main_menu()

    async def main_menu(self):
        """Menú principal de opciones."""
        while True:
            self.show_header("¿CÓMO QUIERES EXPLORAR LA HISTORIA?")

            print("Elige una opción:\n")
            print("  1. 📖 Resumen General (rápido y conciso)")
            print("  2. 📚 Resumen Detallado (profundo y completo)")
            print("  3. 👤 Explorar un Personaje")
            print("  4. 🎭 Explorar un Tema")
            print("  5. ⏱️  Timeline Cronológico")
            print("  6. ⭐ Solo Momentos Clave")
            print("  7. 💬 Hacer una Pregunta")
            print("  8. 🎲 Modo Interactivo (te guío con preguntas)")
            print("  9. 🚪 Salir")
            print()

            try:
                choice = input("👉 Opción (1-9): ").strip()
                print()

                if choice == "1":
                    await self.show_concise_summary()
                elif choice == "2":
                    await self.show_detailed_summary()
                elif choice == "3":
                    await self.explore_character_interactive()
                elif choice == "4":
                    await self.explore_theme_interactive()
                elif choice == "5":
                    await self.show_timeline()
                elif choice == "6":
                    await self.show_key_moments()
                elif choice == "7":
                    await self.ask_question()
                elif choice == "8":
                    await self.interactive_exploration()
                elif choice == "9":
                    print("👋 ¡Hasta luego! Espero haberte ayudado a entender mejor la historia.\n")
                    break
                else:
                    print("⚠️  Opción inválida. Intenta de nuevo.\n")

            except (EOFError, KeyboardInterrupt):
                print("\n\n👋 ¡Hasta luego!\n")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

    async def show_concise_summary(self):
        """Mostrar resumen conciso."""
        self.show_header("RESUMEN CONCISO")

        print("📝 Generando resumen rápido...\n")

        summary = await self.explorer.get_interactive_summary(
            self.graph_id,
            style="concise",
            focus=None
        )

        print(summary)
        print()

        input("Presiona Enter para continuar...")

    async def show_detailed_summary(self):
        """Mostrar resumen detallado."""
        self.show_header("RESUMEN DETALLADO")

        print("¿En qué quieres que me enfoque?\n")
        print("  1. Todo (personajes, temas, plot)")
        print("  2. Personajes y sus relaciones")
        print("  3. Temas y simbolismo")
        print("  4. Solo la trama (plot)")
        print()

        choice = input("👉 Opción (1-4): ").strip()
        print()

        focus_map = {
            "1": None,
            "2": "characters",
            "3": "themes",
            "4": "plot"
        }

        focus = focus_map.get(choice)

        print("📝 Generando resumen detallado...\n")

        summary = await self.explorer.get_interactive_summary(
            self.graph_id,
            style="detailed",
            focus=focus
        )

        print(summary)
        print()

        input("Presiona Enter para continuar...")

    async def explore_character_interactive(self):
        """Explorar personaje de forma interactiva."""
        self.show_header("EXPLORAR PERSONAJE")

        print("¿Qué personaje quieres explorar?\n")
        print("Escribe el nombre (ej: Raskolnikov, Sonia, Porfiry)\n")

        character_name = input("👤 Personaje: ").strip()

        if not character_name:
            print("❌ Nombre vacío\n")
            return

        print(f"\n🔍 Explorando a {character_name.title()}...\n")

        char_data = await self.explorer.explore_character(self.graph_id, character_name)

        if not char_data:
            print(f"❌ No encontré a '{character_name}' en la historia.\n")
            return

        # Generar explicación con IA
        prompt = f"""Explica este personaje de forma clara y atractiva para un estudiante:

PERSONAJE: {char_data.get('c', {}).get('name', character_name)}
ROL: {char_data.get('c', {}).get('role', 'unknown')}
DESCRIPCIÓN: {char_data.get('c', {}).get('description', 'N/A')}

ACCIONES PRINCIPALES:
{chr(10).join([f"  - {a.get('accion')}: {a.get('evento')}" for a in char_data.get('acciones', [])[:5]])}

RELACIONES:
{chr(10).join([f"  - {r.get('tipo')} con {r.get('con')}" for r in char_data.get('relaciones', [])[:5]])}

Explica:
1. Quién es y su rol en la historia
2. Sus acciones más importantes
3. Sus relaciones clave
4. Su desarrollo/arco narrativo
5. Por qué es importante para la historia

Usa lenguaje accesible y atractivo.

EXPLICACIÓN:"""

        try:
            explanation = await self.vertex_client.generate(prompt, temperature=0.7)
            print(explanation)
            print()
        except Exception as e:
            print(f"Error generando explicación: {e}\n")

        # Opciones adicionales
        print("\n¿Qué más quieres saber?")
        print("  1. Sus motivaciones psicológicas")
        print("  2. Cómo cambia a través de la historia")
        print("  3. Comparar con otro personaje")
        print("  4. Volver al menú")
        print()

        choice = input("👉 Opción: ").strip()

        if choice == "1":
            await self.explain_character_psychology(character_name)
        elif choice == "2":
            await self.show_character_arc(character_name)
        elif choice == "3":
            await self.compare_characters(character_name)

        input("\nPresiona Enter para continuar...")

    async def interactive_exploration(self):
        """Modo de exploración guiada con preguntas."""
        self.show_header("MODO INTERACTIVO - EXPLORACIÓN GUIADA")

        print("📚 Te voy a hacer preguntas para entender qué te interesa")
        print("   y te guiaré por la historia según tus intereses.\n")

        # Pregunta 1: Nivel de conocimiento
        print("🤔 Pregunta 1: ¿Ya leíste la historia?")
        print("   a) Sí, la leí completa")
        print("   b) La empecé pero no terminé")
        print("   c) No, quiero un resumen primero")
        print()

        knowledge = input("👉 Respuesta: ").strip().lower()
        print()

        if knowledge in ['c', 'no']:
            print("📖 Perfecto! Empecemos con un resumen general.\n")
            await self.show_concise_summary()

        # Pregunta 2: Qué te interesa más
        print("\n🤔 Pregunta 2: ¿Qué te interesa más de las historias?")
        print("   a) Los personajes y sus relaciones")
        print("   b) Los temas y significados profundos")
        print("   c) La trama y qué pasa")
        print("   d) El contexto histórico/social")
        print()

        interest = input("👉 Respuesta: ").strip().lower()
        print()

        if interest in ['a']:
            print("👥 ¡Excelente! Vamos a explorar los personajes.\n")
            await self.character_journey()
        elif interest in ['b']:
            print("🎭 ¡Genial! Vamos a analizar los temas.\n")
            await self.thematic_exploration()
        elif interest in ['c']:
            print("📖 ¡Perfecto! Vamos a seguir la trama.\n")
            await self.plot_journey()

        input("\nPresiona Enter para volver al menú...")

    async def character_journey(self):
        """Viaje por los personajes."""
        print("🎭 VIAJE POR LOS PERSONAJES\n")
        print("Te voy a explicar cada personaje principal y su arco.\n")

        # Obtener personajes
        overview = await self.explorer.get_story_overview(self.graph_id)
        protagonistas = overview.get('protagonistas', [])

        for char_info in protagonistas[:3]:
            char_name = char_info.get('name', '')
            if not char_name:
                continue

            print(f"\n{'─'*70}")
            print(f"👤 {char_name.upper()}")
            print(f"{'─'*70}\n")

            # Explicación del personaje
            char_data = await self.explorer.explore_character(self.graph_id, char_name)

            # Generar narrativa
            prompt = f"""Cuenta la historia de este personaje de forma narrativa y atractiva:

PERSONAJE: {char_name}
ROL: {char_info.get('role', 'unknown')}

Haz un recorrido narrativo de su arco, mencionando:
- Cómo empieza
- Eventos clave que vive
- Cómo cambia
- Cómo termina

Usa lenguaje narrativo, como contando una historia.
Máximo 200 palabras.

NARRATIVA:"""

            try:
                narrative = await self.vertex_client.generate(prompt, temperature=0.7)
                print(narrative)
                print()
            except:
                print(f"Personaje: {char_name}\n")

            # Pausar entre personajes
            input("Presiona Enter para el siguiente personaje...")

    async def show_timeline(self):
        """Mostrar timeline cronológico."""
        self.show_header("TIMELINE CRONOLÓGICO")

        print("📅 Mostrando eventos en orden cronológico...\n")

        # Implementación simplificada
        print("(Funcionalidad completa próximamente)\n")

        input("Presiona Enter para continuar...")

    async def show_key_moments(self):
        """Mostrar solo momentos clave."""
        self.show_header("MOMENTOS CLAVE")

        print("⭐ Los momentos más importantes de la historia:\n")

        key_events = await self.explorer._get_key_events(self.graph_id, limit=10)

        for i, event in enumerate(key_events, 1):
            print(f"{i}. {event.get('title', 'Unknown')}")
            if event.get('description'):
                print(f"   {event['description'][:120]}...")
            print(f"   Importancia: {'⭐' * event.get('importance', 5)}")
            print()

        input("Presiona Enter para continuar...")

    async def ask_question(self):
        """Hacer una pregunta sobre la historia."""
        self.show_header("PREGUNTA SOBRE LA HISTORIA")

        print("💬 Haz cualquier pregunta sobre la historia.\n")
        print("Ejemplos:")
        print("  - ¿Por qué Raskolnikov comete el crimen?")
        print("  - ¿Qué simboliza Sonia en la historia?")
        print("  - ¿Cuál es el tema principal?")
        print("  - ¿Cómo termina la historia?")
        print()

        question = input("❓ Tu pregunta: ").strip()

        if not question:
            return

        print(f"\n🤔 Pensando...\n")

        answer = await self.explorer.answer_question_with_context(
            self.graph_id,
            question
        )

        print(f"💡 {answer}\n")

        # Preguntar si quiere más
        more = input("¿Quieres hacer otra pregunta? (s/n): ").strip().lower()

        if more in ['s', 'si', 'yes', 'y']:
            await self.ask_question()

    async def explain_character_psychology(self, character_name: str):
        """Explicar psicología del personaje."""
        prompt = f"""Explica la psicología de {character_name} en profundidad:

1. Sus conflictos internos
2. Sus motivaciones profundas
3. Sus miedos
4. Su desarrollo psicológico
5. Su estado mental

Usa análisis psicológico literario.
Máximo 300 palabras.

ANÁLISIS:"""

        print(f"\n🧠 Análisis Psicológico de {character_name.title()}...\n")

        try:
            analysis = await self.vertex_client.generate(prompt, temperature=0.6)
            print(analysis)
            print()
        except:
            print("Error generando análisis.\n")

    async def show_character_arc(self, character_name: str):
        """Mostrar arco del personaje."""
        print(f"\n📈 Arco Narrativo de {character_name.title()}\n")
        print("(Funcionalidad completa próximamente)\n")

    async def compare_characters(self, character1: str):
        """Comparar dos personajes."""
        print(f"\n🔍 Comparar {character1.title()} con...\n")

        character2 = input("👤 Segundo personaje: ").strip()

        if not character2:
            return

        prompt = f"""Compara estos dos personajes de forma profunda:

PERSONAJE 1: {character1}
PERSONAJE 2: {character2}

Analiza:
1. Similitudes en sus roles/funciones
2. Diferencias en sus motivaciones
3. Cómo se relacionan entre sí
4. Contrastes que revelan temas
5. Qué representa cada uno

COMPARACIÓN:"""

        print(f"\n⚖️  Comparando {character1.title()} vs {character2.title()}...\n")

        try:
            comparison = await self.vertex_client.generate(prompt, temperature=0.7)
            print(comparison)
            print()
        except:
            print("Error generando comparación.\n")

    async def thematic_exploration(self):
        """Exploración temática."""
        print("🎭 EXPLORACIÓN TEMÁTICA\n")
        print("(Funcionalidad completa próximamente)\n")

    async def plot_journey(self):
        """Viaje por la trama."""
        print("📖 VIAJE POR LA TRAMA\n")
        print("(Funcionalidad completa próximamente)\n")

    async def explore_theme_interactive(self):
        """Explorar tema de forma interactiva."""
        print("🎭 EXPLORAR TEMA\n")
        print("(Funcionalidad completa próximamente)\n")


async def main():
    """Main function."""
    # Obtener graph_id
    if len(sys.argv) > 1:
        graph_id = sys.argv[1]
    else:
        print("\n🔍 Buscando historias disponibles...\n")
        print("💡 Tip: Primero extrae una historia:")
        print("   ./extract_kg.sh crimen_castigo.txt -y\n")
        print("   Luego usa el graph_id mostrado.\n")

        graph_id = input("📖 Graph ID de la historia: ").strip()

        if not graph_id:
            print("\n❌ Necesitas un graph_id. Ejecuta primero:")
            print("   ./extract_kg.sh crimen_castigo.txt -y\n")
            return

    # Iniciar tutor
    tutor = InteractiveStoryTutor(graph_id)
    await tutor.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)


