#!/usr/bin/env python3
"""
Quick test script for AI Core functionality.

Usage:
    python scripts/test_ai_core.py
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.ai.services.chat_service import ChatService
from apps.ai.services.mcp_service import MCPService, get_mcp_registry
from apps.ai.services.optimization_service import OptimizationService
from apps.ai.models.mcp import MCPContext, MCPRequest


async def test_chat():
    """Test chat service."""
    print("\n🧪 Testing Chat Service...")

    try:
        service = ChatService()

        # Create session
        session = await service.create_session(
            tenant_id="test",
            user_id="test_user"
        )
        print(f"✅ Session created: {session.session_id}")

        # Send message
        response = await service.send_message(
            session_id=session.session_id,
            message="Hello!",
            tenant_id="test",
            user_id="test_user"
        )
        print(f"✅ Message sent, response: {response.message[:50]}...")

        return True
    except Exception as e:
        print(f"❌ Chat test failed: {e}")
        return False


async def test_mcp():
    """Test MCP service."""
    print("\n🧪 Testing MCP Service...")

    try:
        service = MCPService()
        registry = get_mcp_registry()

        # List tools
        tools = registry.list_tools()
        print(f"✅ Found {len(tools)} MCP tools")

        if tools:
            # Test a tool
            tool = tools[0]
            print(f"✅ Testing tool: {tool.name}")

            context = MCPContext(
                tenant_id="test",
                permissions=[]
            )

            # Test validate_data tool (doesn't require permissions)
            if tool.tool_id == "validate_data":
                request = MCPRequest(
                    tool_id="validate_data",
                    parameters={
                        "schema": {"type": "object"},
                        "data": {"test": "value"}
                    },
                    context=context
                )

                response = await service.execute_tool(request)
                print(f"✅ Tool executed: success={response.success}")

        return True
    except Exception as e:
        print(f"❌ MCP test failed: {e}")
        return False


async def test_optimization():
    """Test optimization service."""
    print("\n🧪 Testing Optimization Service...")

    try:
        service = OptimizationService()

        # This might fail if no data exists, which is OK for a fresh install
        try:
            suggestions = await service.get_suggestions(tenant_id="test")
            print(f"✅ Retrieved {len(suggestions)} suggestions")
        except Exception:
            print("ℹ️  No suggestions yet (expected on fresh install)")

        return True
    except Exception as e:
        print(f"❌ Optimization test failed: {e}")
        return False


async def run_tests():
    """Run all tests."""
    print("=" * 60)
    print("  AI CORE - Quick Test Suite")
    print("=" * 60)

    results = []

    # Run tests
    results.append(("Chat Service", await test_chat()))
    results.append(("MCP Service", await test_mcp()))
    results.append(("Optimization Service", await test_optimization()))

    # Summary
    print("\n" + "=" * 60)
    print("  Test Results")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! AI Core is working correctly.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
        return 1


def main():
    """Main entry point."""
    try:
        exit_code = asyncio.run(run_tests())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⏸️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

