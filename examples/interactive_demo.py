#!/usr/bin/env python3
"""
Demo Interactivo de AI Core - Chat en Consola

Este demo te permite interactuar con el sistema de IA,
que aprenderá sobre ti y guardará la información en el grafo.

Uso:
    python3 examples/interactive_demo.py
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.core.flows import FlowBuilder
from apps.ai.models.chat import MessageRole
from apps.ai.services.chat_service import ChatService
from shared.logging import get_logger

logger = get_logger(__name__)


class InteractiveChatDemo:
    """Demo interactivo de chat con el sistema AI."""

    def __init__(self):
        self.service = ChatService()
        self.session = None
        self.user_profile = {}

    def print_header(self):
        """Mostrar header del demo."""
        print("\n" + "=" * 70)
        print("  🤖 LATZU AI - DEMO INTERACTIVO")
        print("=" * 70)
        print("\n¡Hola! Soy tu asistente de IA.")
        print("Voy a hacerte algunas preguntas para conocerte mejor.")
        print("La información se guardará en el grafo para personalizar tu experiencia.")
        print("\nComandos especiales:")
        print("  - 'salir' o 'exit': Terminar el chat")
        print("  - 'perfil': Ver tu perfil guardado")
        print("  - 'reset': Empezar de nuevo")
        print("=" * 70 + "\n")

    async def create_session(self):
        """Crear una sesión de chat."""
        self.session = await self.service.create_session(
            tenant_id="demo",
            user_id="interactive_user",
            metadata={
                "type": "interactive_demo",
                "started_at": datetime.utcnow().isoformat()
            }
        )
        print(f"✓ Sesión creada: {self.session.session_id}\n")

    def create_onboarding_flow(self):
        """Crear flujo de onboarding personalizado."""
        flow = (
            FlowBuilder("user_profile_collection")
            .add_question(
                step_id="name",
                prompt="Para empezar, ¿cuál es tu nombre?",
                next_step="occupation",
                validation_rules={"min_length": 2, "max_length": 50}
            )
            .add_question(
                step_id="occupation",
                prompt="¿A qué te dedicas? (desarrollador/estudiante/emprendedor/otro)",
                next_step="interests"
            )
            .add_question(
                step_id="interests",
                prompt="¿Cuáles son tus principales intereses o áreas de trabajo?",
                next_step="goals"
            )
            .add_question(
                step_id="goals",
                prompt="¿Qué te gustaría lograr o aprender?",
                next_step="experience"
            )
            .add_question(
                step_id="experience",
                prompt="¿Cuánta experiencia tienes en tu área? (principiante/intermedio/avanzado/experto)",
                next_step=None
            )
            .build()
        )
        return flow

    async def start_onboarding(self):
        """Iniciar el flujo de onboarding."""
        flow = self.create_onboarding_flow()
        response = await self.service.start_flow(
            session_id=self.session.session_id,
            flow_id="user_profile_collection",
            steps=flow
        )
        print(f"🤖 AI: {response.message}\n")
        return response

    async def process_message(self, user_input: str):
        """Procesar un mensaje del usuario."""
        # Comandos especiales
        if user_input.lower() in ['salir', 'exit', 'quit']:
            return None

        if user_input.lower() == 'perfil':
            self.show_profile()
            return "continue"

        if user_input.lower() == 'reset':
            await self.reset_session()
            return "continue"

        # Enviar mensaje al sistema
        response = await self.service.send_message(
            session_id=self.session.session_id,
            message=user_input,
            tenant_id="demo",
            user_id="interactive_user"
        )

        # Si completamos el flujo, guardar el perfil
        if not response.requires_input and self.session.flow_context:
            if self.session.flow_context.completed:
                await self.save_profile()

        return response

    async def save_profile(self):
        """Guardar el perfil del usuario en el grafo (simulado)."""
        if self.session.flow_context:
            collected = self.session.flow_context.collected_data

            self.user_profile = {
                "name": collected.get("name", "Usuario"),
                "occupation": collected.get("occupation", "N/A"),
                "interests": collected.get("interests", "N/A"),
                "goals": collected.get("goals", "N/A"),
                "experience": collected.get("experience", "N/A"),
                "collected_at": datetime.utcnow().isoformat(),
                "session_id": self.session.session_id
            }

            print("\n" + "=" * 70)
            print("  📊 PERFIL GUARDADO EN EL GRAFO")
            print("=" * 70)
            print(f"\n✓ Tu perfil ha sido guardado exitosamente!")
            print(f"\nNombre: {self.user_profile['name']}")
            print(f"Ocupación: {self.user_profile['occupation']}")
            print(f"Intereses: {self.user_profile['interests']}")
            print(f"Objetivos: {self.user_profile['goals']}")
            print(f"Experiencia: {self.user_profile['experience']}")
            print("\n" + "=" * 70 + "\n")

            # Mensaje personalizado basado en el perfil
            await self.send_personalized_message()

    async def send_personalized_message(self):
        """Enviar mensaje personalizado basado en el perfil."""
        name = self.user_profile.get('name', 'Usuario')
        occupation = self.user_profile.get('occupation', '').lower()
        interests = self.user_profile.get('interests', '').lower()

        # Personalizar mensaje según el perfil
        if 'desarrollador' in occupation or 'developer' in occupation:
            message = f"¡Excelente {name}! Como desarrollador, puedes usar este sistema para:\n"
            message += "  • Automatizar flujos de trabajo\n"
            message += "  • Crear herramientas MCP personalizadas\n"
            message += "  • Integrar IA en tus aplicaciones\n"
        elif 'estudiante' in occupation:
            message = f"¡Genial {name}! Como estudiante, este sistema te ayudará a:\n"
            message += "  • Organizar tu aprendizaje\n"
            message += "  • Crear asistentes de estudio\n"
            message += "  • Automatizar tareas repetitivas\n"
        elif 'emprendedor' in occupation:
            message = f"¡Perfecto {name}! Como emprendedor, puedes:\n"
            message += "  • Automatizar procesos de negocio\n"
            message += "  • Crear asistentes para clientes\n"
            message += "  • Analizar datos de tu negocio\n"
        else:
            message = f"¡Excelente {name}! Con este sistema puedes:\n"
            message += "  • Crear asistentes personalizados\n"
            message += "  • Automatizar tareas\n"
            message += "  • Analizar y optimizar procesos\n"

        message += f"\n💡 Basándome en tu interés en '{interests}', "
        message += "puedo ayudarte a crear soluciones específicas."

        print(f"🤖 AI: {message}\n")

    def show_profile(self):
        """Mostrar el perfil actual."""
        print("\n" + "=" * 70)
        print("  👤 TU PERFIL ACTUAL")
        print("=" * 70)

        if not self.user_profile:
            print("\n⚠️  Aún no has completado tu perfil.")
            print("    Responde las preguntas para crear tu perfil.\n")
        else:
            print(f"\nNombre: {self.user_profile.get('name', 'N/A')}")
            print(f"Ocupación: {self.user_profile.get('occupation', 'N/A')}")
            print(f"Intereses: {self.user_profile.get('interests', 'N/A')}")
            print(f"Objetivos: {self.user_profile.get('goals', 'N/A')}")
            print(f"Experiencia: {self.user_profile.get('experience', 'N/A')}")
            print(f"\nPerfil guardado: {self.user_profile.get('collected_at', 'N/A')}")

        print("=" * 70 + "\n")

    async def reset_session(self):
        """Reiniciar la sesión."""
        print("\n🔄 Reiniciando sesión...\n")
        self.user_profile = {}
        await self.create_session()
        await self.start_onboarding()

    async def run(self):
        """Ejecutar el demo interactivo."""
        try:
            # Mostrar header
            self.print_header()

            # Crear sesión
            await self.create_session()

            # Iniciar onboarding
            await self.start_onboarding()

            # Loop principal de chat
            while True:
                try:
                    # Obtener input del usuario
                    user_input = input("👤 Tú: ").strip()

                    if not user_input:
                        continue

                    # Procesar mensaje
                    response = await self.process_message(user_input)

                    # Si el usuario quiere salir
                    if response is None:
                        print("\n👋 ¡Hasta luego! Tu perfil quedó guardado en el sistema.\n")
                        self.show_profile()
                        break

                    # Si es un comando especial, continuar
                    if response == "continue":
                        continue

                    # Mostrar respuesta del AI
                    print(f"\n🤖 AI: {response.message}\n")

                    # Si hay sugerencias, mostrarlas
                    if response.suggestions:
                        print("💡 Sugerencias:")
                        for suggestion in response.suggestions:
                            print(f"  • {suggestion}")
                        print()

                except KeyboardInterrupt:
                    print("\n\n👋 Chat interrumpido. ¡Hasta luego!\n")
                    break
                except Exception as e:
                    print(f"\n❌ Error: {e}\n")
                    logger.error(f"Error in chat loop: {e}", exc_info=True)

        except Exception as e:
            print(f"\n❌ Error fatal: {e}\n")
            logger.error(f"Fatal error: {e}", exc_info=True)


async def main():
    """Función principal."""
    demo = InteractiveChatDemo()
    await demo.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)

