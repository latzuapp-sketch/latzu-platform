#!/bin/bash
# Start Pulsar-based data pipeline system

echo "🚀 Starting Latzu Data Pipeline System"
echo ""

cd "$(dirname "$0")"

echo "1. Starting Pulsar, MinIO, Redis..."
docker-compose -f docker-compose.pulsar.yml up -d

echo ""
echo "Waiting for services..."
sleep 10

echo ""
echo "2. Services started (Docker):"
echo "   ✓ Pulsar: pulsar://localhost:6650"
echo "   ✓ Pulsar Manager: http://localhost:9527"
echo "   ✓ MinIO: http://localhost:9001"
echo "   ✓ Redis: localhost:6379"
echo ""
echo "   Note: Neo4j is in Aura (cloud)"

echo ""
echo "✅ Infrastructure ready!"

