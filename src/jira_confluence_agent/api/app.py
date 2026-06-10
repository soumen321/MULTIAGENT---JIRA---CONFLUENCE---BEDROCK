from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from jira_confluence_agent.service import AgentService

app = FastAPI(title="Jira-Confluence Agent", version="1.0.0")
_service = AgentService()


class QueryRequest(BaseModel):
    user_query: str = Field(..., min_length=3)


class QueryResponse(BaseModel):
    user_query: str
    answer: str
    plan: dict | None = None
    jira_tickets: list[dict] = []
    confluence_docs: list[dict] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(body: QueryRequest) -> QueryResponse:
    try:
        result = _service.query(body.user_query)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return QueryResponse(
        user_query=result.user_query,
        answer=result.answer,
        plan=result.plan.model_dump() if result.plan else None,
        jira_tickets=[t.model_dump() for t in result.jira_tickets],
        confluence_docs=[d.model_dump() for d in result.confluence_docs],
    )
