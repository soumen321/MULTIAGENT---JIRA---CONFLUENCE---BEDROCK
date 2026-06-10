"""Agent 3 — Confluence: fetch documentation based on router plan."""

from jira_confluence_agent.models import ConfluenceDoc, JiraTicket, RouterPlan
from jira_confluence_agent.tools.confluence import ConfluenceClient


def run_confluence_agent(plan: RouterPlan, jira_tickets: list[JiraTicket]) -> list[ConfluenceDoc]:
    if not plan.need_confluence:
        return []

    terms = list(plan.search_terms)
    for ticket in jira_tickets[:2]:
        terms.extend(ticket.summary.split()[:4])

    terms = list(dict.fromkeys(t for t in terms if len(t) > 2))[:6]
    return ConfluenceClient().search(terms)
