# Jira + Confluence + Bedrock Titan — Simple Multi-Agent

A straightforward multi-agent POC. **Bedrock Titan** is the only LLM (used like OpenAI). Jira and Confluence are fetched via REST API. A relevance filter ensures only matching context reaches the final answer.

## Flow

```
User Query
    ↓
① Router Agent (Titan)     → system plan: what to search
    ↓
② Jira Agent (REST)        → tickets
③ Confluence Agent (REST)  → docs
    ↓
④ Relevance Filter         → drop low-score noise
    ↓
⑤ Answer Agent (Titan)     → grounded response only
```

## Project Layout

```
main.py              # local test
main_api.py          # FastAPI server
main_lambda.py       # AWS Lambda
src/jira_confluence_agent/
├── settings.py      # all config
├── llm.py           # Bedrock Titan client
├── models.py        # data models
├── pipeline.py      # orchestrates 5 steps
├── service.py       # query() entry point
├── agents/          # router, jira, confluence, relevance, answer
├── tools/           # Jira + Confluence REST
└── api/app.py       # POST /query
```

## Quick Start

```bash
pip install -e .
copy .env.example .env
# fill in AWS + Atlassian credentials
```

### Local test

```bash
python main.py "What is the resolution for PROJ-123?"
python main.py -i
```

### API

```bash
python main_api.py
curl -X POST http://localhost:8080/query -H "Content-Type: application/json" -d "{\"user_query\": \"How to restart payment service?\"}"
```

### Lambda

```bash
pip install -e ".[lambda]"
# handler: main_lambda.handler
```

## User Query vs System Query

| User Query | System Query (Router output) |
|------------|------------------------------|
| `"Fix timeout in PROJ-123"` | `need_jira=true, jira_keys=["PROJ-123"], search_terms=["timeout"]` |
| `"Payment service runbook"` | `need_confluence=true, search_terms=["payment", "service", "runbook"]` |

## Relevant Responses Only

1. **Relevance filter** scores each ticket/doc against query keywords; drops items below `MIN_RELEVANCE_SCORE`
2. **Answer agent** strict prompt: answer only from provided context; refuses to invent data

## AWS Permissions

- `bedrock:InvokeModel` on `amazon.titan-text-premier-v1:0` (or your chosen Titan model)
