#!/bin/bash
# Quick Start: Neo4j Local con Docker
# Ejecuta: bash QUICK_START_NEO4J.sh

set -e

echo "🚀 Iniciando Neo4j Local para Latzu Platform..."
echo ""

# Verificar si Docker está corriendo
if ! docker ps > /dev/null 2>&1; then
    echo "❌ Docker no está corriendo o no tienes permisos."
    echo "Intenta: sudo systemctl start docker"
    echo "O agrega tu usuario al grupo docker: sudo usermod -aG docker $USER"
    exit 1
fi

# Detener y eliminar contenedor anterior si existe
if docker ps -a | grep -q neo4j; then
    echo "🧹 Limpiando contenedor Neo4j anterior..."
    docker stop neo4j 2>/dev/null || true
    docker rm neo4j 2>/dev/null || true
fi

# Iniciar Neo4j
echo "📦 Iniciando Neo4j 5.15 (Community Edition)..."
docker run -d \
    --name neo4j \
    -p 7474:7474 -p 7687:7687 \
    -e NEO4J_AUTH=neo4j/test1234 \
    neo4j:5.15-community

echo ""
echo "⏳ Esperando 30 segundos para que Neo4j inicie completamente..."
sleep 30

# Crear archivo .env
echo ""
echo "📝 Creando archivo .env..."
cat > .env << 'EOF'
# Neo4j Local Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=test1234
NEO4J_DATABASE=neo4j

# Application Config
ENVIRONMENT=development
EOF

echo "✅ Archivo .env creado"
echo ""

# Verificar conexión
echo "🔍 Verificando conexión a Neo4j..."
if poetry run python scripts/checks.py; then
    echo ""
    echo "✅ Neo4j está funcionando correctamente!"
else
    echo ""
    echo "⚠️ Hubo un problema al conectar. Espera 30 segundos más y ejecuta:"
    echo "   poetry run python scripts/checks.py"
    exit 1
fi

echo ""
echo "📊 Ejecutando migraciones..."
poetry run python scripts/migrate.py

echo ""
echo "🎉 ¡TODO LISTO!"
echo ""
echo "📍 Accesos:"
echo "   Neo4j Browser: http://localhost:7474"
echo "   Usuario: neo4j"
echo "   Password: test1234"
echo ""
echo "🧪 Próximos pasos:"
echo "   1. Ejecutar tests:"
echo "      poetry run pytest -v"
echo ""
echo "   2. Iniciar API:"
echo "      poetry run uvicorn apps.api.main:app --reload"
echo ""
echo "   3. Detener Neo4j cuando termines:"
echo "      docker stop neo4j"
echo ""
echo "   4. Reiniciar Neo4j:"
echo "      docker start neo4j"
echo ""
