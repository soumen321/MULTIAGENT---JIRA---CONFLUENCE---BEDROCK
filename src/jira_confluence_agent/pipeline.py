"""Simple multi-agent pipeline — no LangGraph, linear flow."""

from jira_confluence_agent.agents.answer import run_answer_agent
from jira_confluence_agent.agents.confluence_agent import run_confluence_agent
from jira_confluence_agent.agents.jira_agent import run_jira_agent
from jira_confluence_agent.agents.relevance import filter_relevant
from jira_confluence_agent.agents.router import run_router
from jira_confluence_agent.models import QueryResult


def run_pipeline(user_query: str) -> QueryResult:
    """
    1. Router Agent   → plan (system query)
    2. Jira Agent     → fetch tickets
    3. Confluence Agent → fetch docs
    4. Relevance filter → drop noise
    5. Answer Agent   → grounded response (Titan)
    """
    plan = run_router(user_query)

    raw_tickets = run_jira_agent(plan)
    raw_docs = run_confluence_agent(plan, raw_tickets)

    tickets, docs = filter_relevant(user_query, plan.search_terms, raw_tickets, raw_docs)

    answer = run_answer_agent(user_query, plan, tickets, docs)

    return QueryResult(
        user_query=user_query,
        plan=plan,
        answer=answer,
        jira_tickets=tickets,
        confluence_docs=docs,
    )
