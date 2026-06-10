# Architecture (Simplified)

## 5-step pipeline

| Step | Agent | Tech | Job |
|------|-------|------|-----|
| 1 | Router | Bedrock Titan | User query → system plan |
| 2 | Jira | REST API | Fetch tickets |
| 3 | Confluence | REST API | Fetch docs |
| 4 | Relevance | Python scoring | Keep only matching items |
| 5 | Answer | Bedrock Titan | Grounded response |

## Why this is enough

- No LangGraph, no Knowledge Base, no MCP — fewer moving parts
- Titan handles all LLM work (like calling OpenAI)
- REST APIs handle all data fetching
- Relevance filter + strict answer prompt prevent hallucination

## Entry points

All call `AgentService.query()` → `run_pipeline()`.

- `main.py` — CLI
- `main_api.py` — FastAPI
- `main_lambda.py` — AWS Lambda
