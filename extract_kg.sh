#!/bin/bash
# Extract knowledge graph from a file

if [ $# -eq 0 ]; then
    echo "Usage: $0 archivo.txt [opciones]"
    echo ""
    echo "Examples:"
    echo "  $0 crimen_castigo.txt"
    echo "  $0 arte_guerra.txt -y"
    echo ""
    exit 1
fi

cd "$(dirname "$0")"

python3.12 scripts/extract_kg_from_file.py "$@"

