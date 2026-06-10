from jira_confluence_agent.agents.relevance import filter_relevant
from jira_confluence_agent.models import ConfluenceDoc, JiraTicket


def test_filter_keeps_matching_ticket():
    tickets = [
        JiraTicket(key="PROJ-1", summary="payment timeout error", status="Open", url="http://x"),
        JiraTicket(key="PROJ-2", summary="unrelated UI bug", status="Open", url="http://y"),
    ]
    docs = [
        ConfluenceDoc(id="1", title="Payment Runbook", excerpt="restart payment service", url="http://z"),
        ConfluenceDoc(id="2", title="HR Policy", excerpt="vacation days", url="http://w"),
    ]

    kept_tickets, kept_docs = filter_relevant(
        "payment timeout PROJ-1",
        ["payment", "timeout"],
        tickets,
        docs,
    )

    assert any(t.key == "PROJ-1" for t in kept_tickets)
    assert all(t.key != "PROJ-2" for t in kept_tickets)
    assert any(d.title == "Payment Runbook" for d in kept_docs)
    assert all(d.title != "HR Policy" for d in kept_docs)
