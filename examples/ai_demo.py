"""
Demo completo del sistema AI Core.

Este ejemplo muestra todas las capacidades del sistema AI:
1. Chat interactivo básico
2. Flujos conversacionales
3. Herramientas MCP
4. Tracking automático
5. Análisis y optimización

Uso:
    python examples/ai_demo.py
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.core.flows import FlowBuilder, create_entity_flow, onboarding_flow
from apps.ai.decorators import track_chat_interaction, track_function_call
from apps.ai.models.chat import ChatMessage, MessageRole
from apps.ai.models.interaction import InteractionCategory
from apps.ai.models.mcp import MCPContext, MCPRequest, MCPToolType
from apps.ai.services.chat_service import ChatService
from apps.ai.services.interaction_service import InteractionService
from apps.ai.services.mcp_service import MCPService, mcp_tool
from apps.ai.services.optimization_service import OptimizationService
from shared.logging import get_logger

logger = get_logger(__name__)


# =============================================================================
# DEMO 1: Chat Interactivo Básico
# =============================================================================


async def demo_basic_chat():
    """Demo de chat interactivo básico."""
    print("\n" + "=" * 70)
    print("DEMO 1: Chat Interactivo Básico")
    print("=" * 70 + "\n")

    service = ChatService()

    # Crear sesión
    session = await service.create_session(
        tenant_id="demo",
        user_id="demo_user",
        metadata={"demo": "basic_chat", "timestamp": datetime.utcnow().isoformat()},
    )

    print(f"✓ Sesión creada: {session.session_id}\n")

    # Enviar varios mensajes
    messages = [
        "Hello! What can you help me with?",
        "I need help creating a new customer",
        "Can you show me how to use the API?",
    ]

    for msg in messages:
        print(f"Usuario: {msg}")

        response = await service.send_message(
            session_id=session.session_id,
            message=msg,
            tenant_id="demo",
            user_id="demo_user",
        )

        print(f"AI: {response.message}\n")

        if response.suggestions:
            print(f"Sugerencias: {', '.join(response.suggestions)}\n")

    print(f"✓ Total de mensajes en la sesión: {len(session.messages)}")


# =============================================================================
# DEMO 2: Flujos Conversacionales
# =============================================================================


async def demo_conversational_flows():
    """Demo de flujos conversacionales."""
    print("\n" + "=" * 70)
    print("DEMO 2: Flujos Conversacionales")
    print("=" * 70 + "\n")

    service = ChatService()

    # Crear sesión
    session = await service.create_session(tenant_id="demo", user_id="demo_user")

    # Usar flujo predefinido para crear entidad
    print("Iniciando flujo de creación de 'Project'...\n")

    flow_steps = create_entity_flow("Project")

    response = await service.start_flow(
        session_id=session.session_id, flow_id="create_project", steps=flow_steps
    )

    print(f"AI: {response.message}\n")

    # Simular respuestas del usuario
    user_responses = [
        ("My Awesome Project", "nombre del proyecto"),
        ("A revolutionary AI-powered platform", "descripción"),
        ("yes", "confirmación"),
    ]

    for user_input, context in user_responses:
        print(f"Usuario ({context}): {user_input}")

        response = await service.send_message(
            session_id=session.session_id,
            message=user_input,
            tenant_id="demo",
            user_id="demo_user",
        )

        print(f"AI: {response.message}\n")

        if not response.requires_input:
            print("✓ Flujo completado!")
            break


# =============================================================================
# DEMO 3: Flujo Personalizado con Decisiones
# =============================================================================


async def demo_custom_flow_with_decisions():
    """Demo de flujo personalizado con ramificaciones."""
    print("\n" + "=" * 70)
    print("DEMO 3: Flujo Personalizado con Decisiones")
    print("=" * 70 + "\n")

    service = ChatService()
    session = await service.create_session(tenant_id="demo", user_id="demo_user")

    # Crear flujo personalizado de soporte técnico
    support_flow = (
        FlowBuilder("technical_support")
        .add_question(
            step_id="issue_category",
            prompt="¿Qué tipo de problema tienes? (login/performance/bug/other)",
            next_step="priority",
        )
        .add_decision(
            step_id="priority",
            prompt="¿Qué tan urgente es? (low/medium/high/critical)",
            conditions={
                "critical": "escalate_immediately",
                "high": "assign_senior",
                "medium": "assign_standard",
                "low": "assign_standard",
            },
        )
        .add_action(
            step_id="escalate_immediately",
            prompt="⚠️ Tu caso ha sido escalado inmediatamente. Un ingeniero senior te contactará en los próximos 15 minutos.",
        )
        .add_action(
            step_id="assign_senior",
            prompt="✓ Asignado a ingeniero senior. Tiempo estimado de respuesta: 2 horas.",
        )
        .add_action(
            step_id="assign_standard",
            prompt="✓ Ticket creado. Tiempo estimado de respuesta: 24 horas.",
        )
        .build()
    )

    print("Iniciando flujo de soporte técnico...\n")

    response = await service.start_flow(
        session_id=session.session_id, flow_id="technical_support", steps=support_flow
    )

    print(f"AI: {response.message}\n")

    # Simular interacción
    interactions = [
        ("bug", "categoría"),
        ("critical", "prioridad"),
    ]

    for user_input, context in interactions:
        print(f"Usuario ({context}): {user_input}")

        response = await service.send_message(
            session_id=session.session_id,
            message=user_input,
            tenant_id="demo",
            user_id="demo_user",
        )

        print(f"AI: {response.message}\n")


# =============================================================================
# DEMO 4: Herramientas MCP
# =============================================================================


async def demo_mcp_tools():
    """Demo de herramientas MCP."""
    print("\n" + "=" * 70)
    print("DEMO 4: Herramientas MCP (Model Context Protocol)")
    print("=" * 70 + "\n")

    # Registrar una herramienta personalizada
    @mcp_tool(
        tool_id="calculate_score",
        name="Calculate Score",
        description="Calculate a score based on various metrics",
        tool_type=MCPToolType.COMPUTATION,
        parameters={
            "required": ["metrics"],
            "properties": {
                "metrics": {"type": "object", "description": "Metrics to calculate score from"},
                "weights": {
                    "type": "object",
                    "description": "Optional weights for each metric",
                },
            },
        },
    )
    async def calculate_score(context: MCPContext, parameters: dict):
        """Calculate a weighted score."""
        metrics = parameters.get("metrics", {})
        weights = parameters.get("weights", {})

        # Default equal weights
        if not weights:
            weights = {key: 1.0 for key in metrics.keys()}

        # Calculate weighted score
        total_weight = sum(weights.values())
        score = sum(metrics[key] * weights.get(key, 1.0) for key in metrics.keys())
        normalized_score = (score / total_weight) if total_weight > 0 else 0

        return {
            "score": normalized_score,
            "metrics_count": len(metrics),
            "total_weight": total_weight,
            "calculated_at": datetime.utcnow().isoformat(),
        }

    # Usar la herramienta
    service = MCPService()

    context = MCPContext(
        tenant_id="demo",
        user_id="demo_user",
        permissions=["calculation.execute"],
    )

    request = MCPRequest(
        tool_id="calculate_score",
        parameters={
            "metrics": {"speed": 8.5, "reliability": 9.2, "usability": 7.8, "features": 8.0},
            "weights": {"speed": 1.5, "reliability": 2.0, "usability": 1.0, "features": 1.0},
        },
        context=context,
    )

    print("Ejecutando herramienta MCP: calculate_score")
    print(f"Métricas: {request.parameters['metrics']}")
    print(f"Pesos: {request.parameters['weights']}\n")

    response = await service.execute_tool(request)

    if response.success:
        print("✓ Ejecución exitosa!")
        print(f"Resultado: {response.result}")
        print(f"Duración: {response.duration_ms:.2f}ms")
    else:
        print(f"✗ Error: {response.error}")


# =============================================================================
# DEMO 5: Tracking Automático con Decoradores
# =============================================================================


@track_chat_interaction(
    extract_tenant=lambda args, kwargs: kwargs.get("tenant_id"),
    extract_user=lambda args, kwargs: kwargs.get("user_id"),
)
async def process_user_request(tenant_id: str, user_id: str, request_type: str, data: dict):
    """Función de ejemplo que usa tracking automático."""
    # Simular procesamiento
    await asyncio.sleep(0.1)

    result = {
        "status": "success",
        "request_type": request_type,
        "processed_at": datetime.utcnow().isoformat(),
        "data": data,
    }

    return result


@track_function_call(
    extract_tenant=lambda args, kwargs: kwargs.get("tenant_id"),
)
async def execute_business_logic(tenant_id: str, operation: str, params: dict):
    """Otra función con tracking."""
    await asyncio.sleep(0.05)

    return {"operation": operation, "result": "completed", "params": params}


async def demo_automatic_tracking():
    """Demo de tracking automático."""
    print("\n" + "=" * 70)
    print("DEMO 5: Tracking Automático con Decoradores")
    print("=" * 70 + "\n")

    print("Las siguientes funciones tienen tracking automático:\n")

    # Ejecutar funciones - el tracking es automático
    result1 = await process_user_request(
        tenant_id="demo",
        user_id="demo_user",
        request_type="create_order",
        data={"product_id": "123", "quantity": 5},
    )

    print(f"✓ Función 1 ejecutada: {result1['request_type']}")

    result2 = await execute_business_logic(
        tenant_id="demo", operation="calculate_discount", params={"amount": 100, "percent": 10}
    )

    print(f"✓ Función 2 ejecutada: {result2['operation']}")

    # Simular más interacciones para generar datos
    print("\n Generando más interacciones para análisis...")

    for i in range(5):
        await process_user_request(
            tenant_id="demo",
            user_id="demo_user",
            request_type=f"operation_{i}",
            data={"iteration": i},
        )

    print("\n✓ Todas las interacciones han sido rastreadas automáticamente!")
    print("  Los datos están disponibles para análisis y optimización.")


# =============================================================================
# DEMO 6: Análisis y Auto-Optimización
# =============================================================================


async def demo_optimization_analysis():
    """Demo de análisis y optimización."""
    print("\n" + "=" * 70)
    print("DEMO 6: Análisis y Auto-Optimización")
    print("=" * 70 + "\n")

    opt_service = OptimizationService()
    int_service = InteractionService()

    # Obtener métricas
    print("Analizando métricas de interacciones...\n")

    categories = [
        InteractionCategory.INFORMATION_RETRIEVAL,
        InteractionCategory.DATA_CREATION,
        InteractionCategory.WORKFLOW_EXECUTION,
    ]

    for category in categories:
        metrics = await int_service.get_metrics(tenant_id="demo", category=category, days=1)

        if metrics.total_count > 0:
            success_rate = (metrics.success_count / metrics.total_count) * 100
            print(f"📊 {category.value}:")
            print(f"   Total: {metrics.total_count}")
            print(f"   Success rate: {success_rate:.1f}%")
            print(f"   Avg duration: {metrics.avg_duration_ms:.1f}ms\n")

    # Obtener patrones
    print("\nPatrones de uso detectados:")
    patterns = await int_service.get_interaction_patterns(tenant_id="demo", limit=5)

    for i, pattern in enumerate(patterns, 1):
        print(f"{i}. {pattern.get('type', 'N/A')} - Frecuencia: {pattern.get('frequency', 0)}")

    # Generar sugerencias de optimización
    print("\n\nGenerando sugerencias de optimización...\n")

    suggestions = await opt_service.analyze_and_optimize(tenant_id="demo")

    if suggestions:
        print(f"✓ Se generaron {len(suggestions)} sugerencias:\n")

        for suggestion in suggestions[:3]:  # Mostrar top 3
            print(f"🎯 [{suggestion.priority}/10] {suggestion.title}")
            print(f"   {suggestion.description}")
            print(f"   Impacto: {suggestion.potential_impact}")
            print(f"   Pasos:")
            for step in suggestion.implementation_steps[:2]:  # Primeros 2 pasos
                print(f"     • {step}")
            print()
    else:
        print("ℹ️  No hay suficientes datos para generar sugerencias aún.")
        print("   Ejecuta más operaciones y vuelve a analizar.")


# =============================================================================
# DEMO 7: Flujo de Onboarding Completo
# =============================================================================


async def demo_onboarding_flow():
    """Demo del flujo de onboarding predefinido."""
    print("\n" + "=" * 70)
    print("DEMO 7: Flujo de Onboarding Completo")
    print("=" * 70 + "\n")

    service = ChatService()
    session = await service.create_session(tenant_id="demo", user_id="new_user_123")

    # Obtener flujo de onboarding
    flow = onboarding_flow()

    print("Iniciando onboarding de nuevo usuario...\n")

    response = await service.start_flow(
        session_id=session.session_id, flow_id="user_onboarding", steps=flow
    )

    print(f"AI: {response.message}\n")

    # Simular respuestas del usuario
    user_journey = [
        ("Alice Smith", "nombre"),
        ("developer", "rol"),
        ("Python, JavaScript, Go", "lenguajes"),
    ]

    for user_input, context in user_journey:
        print(f"Usuario ({context}): {user_input}")

        response = await service.send_message(
            session_id=session.session_id,
            message=user_input,
            tenant_id="demo",
            user_id="new_user_123",
        )

        print(f"AI: {response.message}\n")

    print("✓ Onboarding completado!\n")


# =============================================================================
# MAIN - Ejecutar todos los demos
# =============================================================================


async def main():
    """Ejecutar todos los demos."""
    print("\n" + "=" * 70)
    print("  LATZU AI CORE - DEMO COMPLETO")
    print("=" * 70)

    demos = [
        ("Chat Básico", demo_basic_chat),
        ("Flujos Conversacionales", demo_conversational_flows),
        ("Flujos con Decisiones", demo_custom_flow_with_decisions),
        ("Herramientas MCP", demo_mcp_tools),
        ("Tracking Automático", demo_automatic_tracking),
        ("Análisis y Optimización", demo_optimization_analysis),
        ("Onboarding Completo", demo_onboarding_flow),
    ]

    for name, demo_func in demos:
        try:
            await demo_func()
            await asyncio.sleep(1)  # Pausa entre demos
        except Exception as e:
            print(f"\n✗ Error en {name}: {e}\n")
            logger.error(f"Demo error: {e}", exc_info=True)

    print("\n" + "=" * 70)
    print("  DEMO COMPLETO - ¡Gracias!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())

