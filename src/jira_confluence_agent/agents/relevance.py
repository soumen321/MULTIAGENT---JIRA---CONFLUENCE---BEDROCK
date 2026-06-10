"""Relevance filter — keep only context that matches the user query."""

from jira_confluence_agent.models import ConfluenceDoc, JiraTicket
from jira_confluence_agent.settings import get_settings


def _score(text: str, terms: list[str]) -> float:
    if not text or not terms:
        return 0.0
    haystack = text.lower()
    hits = sum(1 for t in terms if t.lower() in haystack)
    return hits / len(terms)


def filter_relevant(
    user_query: str,
    plan_terms: list[str],
    tickets: list[JiraTicket],
    docs: list[ConfluenceDoc],
) -> tuple[list[JiraTicket], list[ConfluenceDoc]]:
    """Score and drop low-relevance items before the answer agent runs."""
    settings = get_settings()
    terms = list(dict.fromkeys([*plan_terms, *[w for w in user_query.split() if len(w) > 3]]))
    min_score = settings.min_relevance_score

    relevant_tickets: list[JiraTicket] = []
    for ticket in tickets:
        text = f"{ticket.key} {ticket.summary} {ticket.description} {ticket.resolution or ''}"
        score = max(_score(text, terms), 1.0 if ticket.key in user_query else 0.0)
        if score >= min_score:
            ticket.relevance_score = round(score, 2)
            relevant_tickets.append(ticket)

    relevant_docs: list[ConfluenceDoc] = []
    for doc in docs:
        text = f"{doc.title} {doc.excerpt}"
        score = _score(text, terms)
        if score >= min_score:
            doc.relevance_score = round(score, 2)
            relevant_docs.append(doc)

    relevant_tickets.sort(key=lambda t: t.relevance_score, reverse=True)
    relevant_docs.sort(key=lambda d: d.relevance_score, reverse=True)

    return relevant_tickets[: settings.max_jira_results], relevant_docs[: settings.max_confluence_results]
