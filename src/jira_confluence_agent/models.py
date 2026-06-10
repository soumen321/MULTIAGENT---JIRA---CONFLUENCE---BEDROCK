from pydantic import BaseModel, Field


class RouterPlan(BaseModel):
    """System query produced by the Router Agent."""

    need_jira: bool = False
    need_confluence: bool = False
    jira_keys: list[str] = Field(default_factory=list)
    search_terms: list[str] = Field(default_factory=list)
    reasoning: str = ""


class JiraTicket(BaseModel):
    key: str
    summary: str
    status: str
    description: str = ""
    url: str
    resolution: str | None = None
    relevance_score: float = 0.0


class ConfluenceDoc(BaseModel):
    id: str
    title: str
    excerpt: str
    url: str
    relevance_score: float = 0.0


class QueryResult(BaseModel):
    user_query: str
    plan: RouterPlan | None = None
    answer: str
    jira_tickets: list[JiraTicket] = Field(default_factory=list)
    confluence_docs: list[ConfluenceDoc] = Field(default_factory=list)
