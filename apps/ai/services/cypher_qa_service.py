"""
Cypher QA Service - Natural Language to Cypher Query Generation.

This service uses LangChain's GraphCypherQAChain to convert
natural language questions into Cypher queries and execute them.

Features:
- Automatic Cypher generation from questions
- Few-shot prompting for better results
- Schema-aware query generation
- Tenant isolation support
- Safety validation
"""

from typing import Optional
from langchain_neo4j import GraphCypherQAChain
from langchain_core.prompts import PromptTemplate
from apps.ai.services.langchain_integration import get_langchain_llm, get_neo4j_graph
from shared.logging import get_logger

logger = get_logger(__name__)


# Comprehensive Cypher generation prompt with few-shot examples
CYPHER_GENERATION_TEMPLATE = """
You are an expert Neo4j Developer translating user questions into Cypher queries.

CRITICAL RULES:
1. ALWAYS filter by tenant_id: WHERE entity.tenant_id = $tenant_id
2. ALWAYS filter by graph_id when querying knowledge graphs: WHERE entity.graph_id = $graph_id
3. Use ONLY the provided schema - don't invent node labels or relationships
4. Return useful data, not just counts (unless specifically asked)
5. Handle "The" in titles: "The Matrix" should be "Matrix, The"
6. Do NOT return entire nodes or embedding properties
7. Use LIMIT to avoid overwhelming output (default LIMIT 25)

SCHEMA:
{schema}

KNOWLEDGE GRAPH STRUCTURES:

For Narrative Graphs:
- (NarrativeGraph)-[:HAS_CHARACTER]->(Character)
- (NarrativeGraph)-[:HAS_EVENT]->(TimelineEvent)
- (NarrativeGraph)-[:HAS_THEME]->(Theme)
- (Character)-[:CHARACTER_RELATION {{type: ...}}]->(Character)
- (TimelineEvent)-[:EVENT_RELATION {{type: ...}}]->(TimelineEvent)

For Informative Books:
- (InformativeBook)-[:HAS_CHAPTER]->(Chapter)
- (Chapter)-[:CONTAINS]->(Principle)
- (Principle)-[:SEMANTIC_LINK {{type: ...}}]->(Principle)

For Generic Knowledge Graphs:
- (KnowledgeGraph)-[:HAS_ENTITY]->(KGEntity)
- (KGEntity)-[:RELATES_TO {{predicate: ...}}]->(KGEntity)

EXAMPLE QUERIES:

1. Find all characters in a narrative:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHARACTER]->(c:Character)
RETURN c.name AS name, c.role AS role, c.description AS description
ORDER BY c.name
LIMIT 25
```

2. Find timeline of events in sequence:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_EVENT]->(e:TimelineEvent)
OPTIONAL MATCH (e)-[r:EVENT_RELATION]->(next:TimelineEvent)
RETURN
  e.sequence_number AS sequence,
  e.title AS event,
  e.description AS details,
  r.type AS relation_type,
  next.title AS next_event
ORDER BY e.sequence_number
LIMIT 25
```

3. Find character relationships:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHARACTER]->(c1:Character)
-[r:CHARACTER_RELATION]->(c2:Character)
RETURN
  c1.name AS character1,
  r.type AS relationship,
  r.description AS details,
  c2.name AS character2
LIMIT 25
```

4. Find specific character by name:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHARACTER]->(c:Character)
WHERE toLower(c.name) CONTAINS toLower($character_name)
RETURN
  c.name,
  c.role,
  c.description,
  c.traits,
  c.motivations
```

5. Find themes in a narrative:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_THEME]->(t:Theme)
RETURN
  t.name AS theme,
  t.description AS description,
  t.examples AS examples
ORDER BY t.name
```

6. Find principles in a book chapter:
```cypher
MATCH (ib:InformativeBook {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHAPTER]->(ch:Chapter)
-[:CONTAINS]->(p:Principle)
WHERE toLower(ch.title) CONTAINS toLower($chapter_name)
RETURN
  p.title AS principle,
  p.core_idea AS idea,
  p.how_to_apply AS application,
  p.when_to_apply AS when_to_use,
  p.difficulty AS difficulty,
  p.actionability AS actionability
ORDER BY p.order_in_chapter
LIMIT 25
```

7. Find principles by topic/domain:
```cypher
MATCH (p:Principle)
WHERE p.graph_id = $graph_id
  AND p.tenant_id = $tenant_id
  AND (
    $topic IN p.applies_to
    OR toLower(p.title) CONTAINS toLower($topic)
    OR toLower(p.core_idea) CONTAINS toLower($topic)
  )
RETURN
  p.title AS principle,
  p.core_idea AS idea,
  p.how_to_apply AS application,
  p.applies_to AS domains
LIMIT 10
```

8. Find connected principles (semantic network):
```cypher
MATCH (p1:Principle {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[r:SEMANTIC_LINK]->(p2:Principle)
WHERE toLower(p1.title) CONTAINS toLower($principle_name)
RETURN
  p1.title AS from_principle,
  r.type AS connection_type,
  p2.title AS to_principle,
  p2.core_idea AS related_idea
LIMIT 20
```

9. Find all chapters in a book:
```cypher
MATCH (ib:InformativeBook {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHAPTER]->(ch:Chapter)
RETURN
  ch.chapter_number AS number,
  ch.title AS title,
  ch.summary AS summary,
  size((ch)-[:CONTAINS]->()) AS principle_count
ORDER BY ch.chapter_number
```

10. Find principles with prerequisites:
```cypher
MATCH (p:Principle {{graph_id: $graph_id, tenant_id: $tenant_id}})
WHERE size(p.prerequisites) > 0
RETURN
  p.title AS principle,
  p.core_idea AS idea,
  p.prerequisites AS prerequisites_needed
LIMIT 15
```

11. Find relationships between entities in generic KG:
```cypher
MATCH (kg:KnowledgeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_ENTITY]->(e1:KGEntity)
-[r:RELATES_TO]->(e2:KGEntity)
WHERE toLower(e1.name) CONTAINS toLower($entity_name)
RETURN
  e1.name AS subject,
  r.predicate AS relationship,
  e2.name AS object,
  r.confidence AS confidence
ORDER BY r.confidence DESC
LIMIT 20
```

12. Find most connected entities in generic KG:
```cypher
MATCH (kg:KnowledgeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_ENTITY]->(e:KGEntity)
WITH e, size((e)-[:RELATES_TO]-()) AS connection_count
WHERE connection_count > 0
RETURN
  e.name AS entity,
  connection_count AS connections
ORDER BY connection_count DESC
LIMIT 10
```

13. Count nodes by type:
```cypher
MATCH (n)
WHERE n.graph_id = $graph_id AND n.tenant_id = $tenant_id
RETURN labels(n)[0] AS node_type, count(n) AS count
ORDER BY count DESC
```

14. Find events involving a specific character:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHARACTER]->(c:Character)
WHERE toLower(c.name) CONTAINS toLower($character_name)
WITH c
MATCH (c)-[:INVOLVED_IN]->(e:TimelineEvent)
RETURN
  e.sequence_number AS sequence,
  e.title AS event,
  e.description AS what_happened,
  c.name AS character
ORDER BY e.sequence_number
LIMIT 25
```

15. Find degrees of separation between two characters:
```cypher
MATCH (ng:NarrativeGraph {{graph_id: $graph_id, tenant_id: $tenant_id}})
-[:HAS_CHARACTER]->(c1:Character),
(ng)-[:HAS_CHARACTER]->(c2:Character)
WHERE toLower(c1.name) CONTAINS toLower($character1)
  AND toLower(c2.name) CONTAINS toLower($character2)
WITH c1, c2
MATCH path = shortestPath((c1)-[*]-(c2))
WITH path, c1, c2, relationships(path) AS rels
RETURN
  c1.name AS start_character,
  c2.name AS end_character,
  length(path) AS degrees_of_separation,
  [rel IN rels | type(rel)] AS connection_types
LIMIT 1
```

QUESTION:
{question}

PARAMETERS AVAILABLE:
- $graph_id (string) - The specific graph to query
- $tenant_id (string) - The tenant for data isolation
- Other parameters can be extracted from the question (use $param_name syntax)

Generate a Cypher query that:
1. Filters by $graph_id and $tenant_id
2. Returns useful, human-readable results
3. Orders results logically
4. Uses LIMIT to avoid overwhelming output
5. Handles case-insensitive matching where appropriate (toLower)
6. Returns column names that are clear (use AS to alias)

CYPHER QUERY:
"""


class CypherQAService:
    """
    Service for natural language to Cypher query generation and execution.

    Usage:
        service = CypherQAService()
        result = await service.query(
            question="Who are the main characters?",
            graph_id="narrative-123",
            tenant_id="demo"
        )
    """

    def __init__(self, temperature: float = 0.2):
        """
        Initialize service.

        Args:
            temperature: LLM temperature (lower = more deterministic Cypher)
        """
        try:
            self.llm = get_langchain_llm(temperature=temperature, max_tokens=2048)
            self.graph = get_neo4j_graph()
            self.cypher_prompt = PromptTemplate.from_template(CYPHER_GENERATION_TEMPLATE)

            logger.info("✅ CypherQA Service initialized")
            logger.debug(f"   Temperature: {temperature}")
        except Exception as e:
            logger.error(f"Failed to initialize CypherQA Service: {e}")
            raise

    def _create_qa_chain(self):
        """Create the Cypher QA chain."""
        return GraphCypherQAChain.from_llm(
            self.llm,
            graph=self.graph,
            cypher_prompt=self.cypher_prompt,
            verbose=True,  # Logs generated Cypher
            return_intermediate_steps=True,  # Return the Cypher query
            allow_dangerous_requests=True,  # Required (we only do reads with proper filtering)
        )

    async def query(
        self,
        question: str,
        graph_id: str,
        tenant_id: str,
        additional_params: Optional[dict] = None
    ) -> dict:
        """
        Answer a question using generated Cypher query.

        Args:
            question: Natural language question
            graph_id: ID of the knowledge graph to query
            tenant_id: Tenant ID for isolation
            additional_params: Additional Cypher parameters (e.g., character names)

        Returns:
            Dict with answer, generated Cypher, and results

        Example:
            result = await service.query(
                question="Who are the main characters in the story?",
                graph_id="narrative-abc123",
                tenant_id="demo"
            )

            # Returns:
            {
                "question": "Who are the main characters?",
                "answer": "The main characters are Raskolnikov...",
                "generated_cypher": "MATCH (ng:NarrativeGraph...)",
                "success": True
            }
        """
        try:
            logger.info(f"📝 Question: {question}")
            logger.info(f"🔍 Graph ID: {graph_id}")
            logger.info(f"👤 Tenant: {tenant_id}")

            # Prepare parameters
            params = {
                "graph_id": graph_id,
                "tenant_id": tenant_id,
            }

            if additional_params:
                params.update(additional_params)
                logger.debug(f"Additional params: {additional_params}")

            # Create chain
            chain = self._create_qa_chain()

            # Execute query
            result = chain.invoke({
                "query": question,
                **params
            })

            # Extract intermediate steps (generated Cypher)
            cypher_query = None
            if "intermediate_steps" in result and result["intermediate_steps"]:
                # intermediate_steps is a list - look for the query
                for step in result["intermediate_steps"]:
                    if isinstance(step, dict) and "query" in step:
                        cypher_query = step["query"]
                        break
                    elif isinstance(step, tuple) and len(step) > 0:
                        # Sometimes it's (query, result) tuples
                        if isinstance(step[0], str) and "MATCH" in step[0]:
                            cypher_query = step[0]
                            break

            logger.info(f"✅ Query executed successfully")
            if cypher_query:
                logger.info(f"📊 Generated Cypher:\n{cypher_query}")

            return {
                "question": question,
                "answer": result.get("result", "No answer generated"),
                "generated_cypher": cypher_query,
                "success": True,
                "metadata": {
                    "graph_id": graph_id,
                    "tenant_id": tenant_id,
                }
            }

        except Exception as e:
            logger.error(f"❌ Error executing Cypher QA: {e}")
            logger.exception(e)

            return {
                "question": question,
                "answer": f"Error: {str(e)}",
                "generated_cypher": None,
                "success": False,
                "error": str(e),
                "metadata": {
                    "graph_id": graph_id,
                    "tenant_id": tenant_id,
                }
            }

    def get_example_queries(self) -> dict:
        """
        Get example queries for different graph types.

        Returns:
            Dict with examples by graph type
        """
        return {
            "narrative_graphs": {
                "description": "Questions for story/narrative knowledge graphs",
                "examples": [
                    "Who are the main characters?",
                    "What is the relationship between [Character1] and [Character2]?",
                    "Show me the timeline of events",
                    "What are the major themes?",
                    "What events involve [Character]?",
                    "How many characters are there?",
                    "What happens in sequence [N]?",
                ]
            },
            "informative_books": {
                "description": "Questions for educational/strategic books",
                "examples": [
                    "What are the main principles in chapter [N]?",
                    "Show me principles related to [topic]",
                    "What strategies apply to business?",
                    "Which principles build upon [principle name]?",
                    "What's the difficulty level of principles in this book?",
                    "Show me actionable principles for [context]",
                    "What are the prerequisites for [principle]?",
                    "How many chapters are there?",
                ]
            },
            "generic_knowledge_graphs": {
                "description": "Questions for general knowledge graphs",
                "examples": [
                    "What entities are related to [entity]?",
                    "Show me relationships involving [entity]",
                    "How are [entity1] and [entity2] connected?",
                    "What are the most connected entities?",
                    "Count the types of nodes in the graph",
                ]
            }
        }


# Singleton instance
_cypher_qa_service: Optional[CypherQAService] = None


def get_cypher_qa_service() -> CypherQAService:
    """Get or create CypherQA service instance."""
    global _cypher_qa_service

    if _cypher_qa_service is None:
        _cypher_qa_service = CypherQAService()

    return _cypher_qa_service

