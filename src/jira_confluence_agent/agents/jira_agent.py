"""Agent 2 — Jira: fetch tickets based on router plan."""

from jira_confluence_agent.models import JiraTicket, RouterPlan
from jira_confluence_agent.tools.jira import JiraClient


def run_jira_agent(plan: RouterPlan) -> list[JiraTicket]:
    if not plan.need_jira:
        return []

    client = JiraClient()
    tickets: list[JiraTicket] = []
    seen: set[str] = set()

    for key in plan.jira_keys:
        ticket = client.get_issue(key)
        if ticket and ticket.key not in seen:
            tickets.append(ticket)
            seen.add(ticket.key)

    if plan.search_terms:
        for ticket in client.search(plan.search_terms):
            if ticket.key not in seen:
                tickets.append(ticket)
                seen.add(ticket.key)

    return tickets
