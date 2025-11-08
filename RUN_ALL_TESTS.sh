#!/bin/bash
# Run complete system test suite

clear
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║         🧪 LATZU PLATFORM - SYSTEM TESTS 🧪                       ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

python3.12 tests/test_complete_system.py

exit $?

