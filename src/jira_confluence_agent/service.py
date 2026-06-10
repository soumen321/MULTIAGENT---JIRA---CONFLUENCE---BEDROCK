from jira_confluence_agent.models import QueryResult
from jira_confluence_agent.pipeline import run_pipeline


class AgentService:
    def query(self, user_query: str) -> QueryResult:
        return run_pipeline(user_query.strip())
