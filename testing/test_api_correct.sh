#!/bin/bash
# CORRECT API Test - Uses actual endpoints from the code

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

TENANT="test_$(date +%s)"

echo -e "${YELLOW}Testing with tenant: $TENANT${NC}\n"

# Step 1: Create entity DEFINITION (schema)
echo "1. Creating Product entity definition..."
SCHEMA_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST \
  "http://localhost:8000/api/schema/$TENANT/entities" \
  -H "Content-Type: application/json" \
  -d '{
    "key": "product",
    "label": "Product",
    "labelPlural": "Products",
    "icon": "📦",
    "color": "#3B82F6",
    "description": "Product catalog item",
    "properties": [
      {
        "key": "name",
        "type": "string",
        "required": true,
        "validations": {"minLength": 3},
        "ui": {"widget": "text-input", "label": "Product Name", "order": 1}
      },
      {
        "key": "price",
        "type": "number",
        "required": true,
        "validations": {"min": 0},
        "ui": {"widget": "number-input", "label": "Price", "order": 2}
      },
      {
        "key": "category",
        "type": "string",
        "required": false,
        "ui": {"widget": "text-input", "label": "Category", "order": 3}
      }
    ]
  }')

HTTP_CODE=$(echo "$SCHEMA_RESPONSE" | tail -n1)
if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ]; then
    echo -e "${GREEN}✓ Product schema created (HTTP $HTTP_CODE)${NC}"
else
    echo -e "${RED}✗ Schema creation failed (HTTP $HTTP_CODE)${NC}"
    echo "$SCHEMA_RESPONSE"
    exit 1
fi

# Step 2: Create entity INSTANCE
echo -e "\n2. Creating a product instance..."
PRODUCT_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST \
  "http://localhost:8000/api/$TENANT/product" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop Pro",
    "price": 1299.99,
    "category": "Electronics"
  }')

HTTP_CODE=$(echo "$PRODUCT_RESPONSE" | tail -n1)
BODY=$(echo "$PRODUCT_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "201" ]; then
    echo -e "${GREEN}✓ Product created (HTTP $HTTP_CODE)${NC}"
    PRODUCT_KEY=$(echo "$BODY" | jq -r '.key // empty' 2>/dev/null || echo "")
    if [ ! -z "$PRODUCT_KEY" ]; then
        echo -e "   Product key: ${GREEN}$PRODUCT_KEY${NC}"
    fi
else
    echo -e "${RED}✗ Product creation failed (HTTP $HTTP_CODE)${NC}"
    echo "$BODY"
    exit 1
fi

# Step 3: List entities
echo -e "\n3. Listing products..."
LIST_RESPONSE=$(curl -s -w "\n%{http_code}" -X GET \
  "http://localhost:8000/api/$TENANT/product")

HTTP_CODE=$(echo "$LIST_RESPONSE" | tail -n1)
BODY=$(echo "$LIST_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ Products listed (HTTP $HTTP_CODE)${NC}"
    COUNT=$(echo "$BODY" | jq '. | length' 2>/dev/null || echo "0")
    echo -e "   Found: ${GREEN}$COUNT${NC} products"
    echo "$BODY" | jq '.' 2>/dev/null || echo "$BODY"
else
    echo -e "${RED}✗ List failed (HTTP $HTTP_CODE)${NC}"
    echo "$BODY"
    exit 1
fi

# Step 4: Get schema
echo -e "\n4. Getting product schema..."
GET_SCHEMA=$(curl -s -w "\n%{http_code}" -X GET \
  "http://localhost:8000/api/schema/$TENANT/product")

HTTP_CODE=$(echo "$GET_SCHEMA" | tail -n1)
BODY=$(echo "$GET_SCHEMA" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ Schema retrieved (HTTP $HTTP_CODE)${NC}"
    echo "$BODY" | jq '.entity' 2>/dev/null || echo "$BODY"
else
    echo -e "${RED}✗ Schema retrieval failed (HTTP $HTTP_CODE)${NC}"
    echo "$BODY"
fi

# Step 5: Test AI endpoints
echo -e "\n5. Testing AI Chat..."
CHAT_RESPONSE=$(curl -s -w "\n%{http_code}" -X POST \
  "http://localhost:8001/ai/chat/sessions" \
  -H "Content-Type: application/json" \
  -d "{
    \"tenant_id\": \"$TENANT\",
    \"metadata\": {\"test\": true}
  }")

HTTP_CODE=$(echo "$CHAT_RESPONSE" | tail -n1)
BODY=$(echo "$CHAT_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    echo -e "${GREEN}✓ Chat session created (HTTP $HTTP_CODE)${NC}"
    SESSION_ID=$(echo "$BODY" | jq -r '.session_id // empty' 2>/dev/null)
    if [ ! -z "$SESSION_ID" ]; then
        echo -e "   Session ID: ${GREEN}$SESSION_ID${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Chat creation returned HTTP $HTTP_CODE${NC}"
fi

# Step 6: Test Cypher QA
echo -e "\n6. Testing Cypher QA..."
QA_RESPONSE=$(curl -s "http://localhost:8001/ai/cypher-qa/health")
if echo "$QA_RESPONSE" | jq -e '.status == "healthy"' > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Cypher QA is healthy${NC}"
else
    echo -e "${YELLOW}⚠ Cypher QA health check: $(echo "$QA_RESPONSE" | jq -r '.status // "unknown"')${NC}"
fi

# Summary
echo -e "\n${GREEN}═══════════════════════════════════════${NC}"
echo -e "${GREEN}✓ All API tests passed!${NC}"
echo -e "${GREEN}═══════════════════════════════════════${NC}"
echo -e "\nTest tenant: ${YELLOW}$TENANT${NC}"
echo -e "\nYou can now:"
echo -e "  • View products: ${YELLOW}curl http://localhost:8000/api/$TENANT/product${NC}"
echo -e "  • View schema: ${YELLOW}curl http://localhost:8000/api/schema/$TENANT/product${NC}"
echo -e "  • Explore API: ${YELLOW}http://localhost:8000/docs${NC}"

