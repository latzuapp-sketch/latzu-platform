#!/bin/bash
# Run complete system test suite

clear

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo "║         🧪 LATZU PLATFORM - COMPLETE SYSTEM TEST SUITE 🧪         ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

echo "📋 Pre-flight checks..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found"
    echo "   Run: cp .env.clean .env"
    exit 1
fi

echo "✓ .env configured"

# Check Docker services
echo ""
echo "🐳 Checking Docker services..."
echo ""

check_service() {
    if docker ps | grep -q $1; then
        echo "   ✓ $2 running"
        return 0
    else
        echo "   ⚠️  $2 not running"
        return 1
    fi
}

check_service "pulsar" "Pulsar"
check_service "minio" "MinIO"
check_service "redis" "Redis"

echo ""
echo "💡 If services not running, start with:"
echo "   ./START_PULSAR_SYSTEM.sh"
echo ""

# Ask to continue
read -p "Continue with tests? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Tests cancelled"
    exit 0
fi

echo ""
echo "🚀 Running complete system test suite..."
echo ""

# Run tests
python3.12 tests/test_complete_system.py

exit_code=$?

echo ""
if [ $exit_code -eq 0 ]; then
    echo "╔════════════════════════════════════════════════════════════════════╗"
    echo "║                                                                    ║"
    echo "║                    ✅ ALL TESTS PASSED ✅                          ║"
    echo "║                                                                    ║"
    echo "║              System is ready for production use!                  ║"
    echo "║                                                                    ║"
    echo "╚════════════════════════════════════════════════════════════════════╝"
else
    echo "╔════════════════════════════════════════════════════════════════════╗"
    echo "║                                                                    ║"
    echo "║                  ⚠️  SOME TESTS FAILED ⚠️                         ║"
    echo "║                                                                    ║"
    echo "║             Check output above for details                         ║"
    echo "║                                                                    ║"
    echo "╚════════════════════════════════════════════════════════════════════╝"
fi

echo ""

exit $exit_code

