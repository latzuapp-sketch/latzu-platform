#!/bin/bash
# Run interactive chat demo

clear
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║          🤖 LATZU AI - INTERACTIVE CHAT 🤖                 ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")"

python3.12 examples/interactive_demo.py

