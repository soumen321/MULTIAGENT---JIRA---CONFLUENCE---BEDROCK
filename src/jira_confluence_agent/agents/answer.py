"""Agent 4 — Answer: grounded response using only filtered context (Titan)."""

from jira_confluence_agent.llm import ask
from jira_confluence_agent.models import ConfluenceDoc, JiraTicket, RouterPlan

SYSTEM = """You are a support assistant. Answer ONLY using the Jira tickets and Confluence pages provided below.

Rules:
- If no relevant context is provided, say: "I could not find relevant information in Jira or Confluence for this question."
- Do NOT invent tickets, pages, steps, or resolutions.
- Cite Jira keys and page titles when you use them.
- Be concise and actionable.
- If context is partial, answer what you can and state what is missing.
"""


def run_answer_agent(
    user_query: str,
    plan: RouterPlan,
    tickets: list[JiraTicket],
    docs: list[ConfluenceDoc],
) -> str:
    if not plan.need_jira and not plan.need_confluence:
        return (
            "Please provide more detail — include a Jira ticket key (e.g. PROJ-123), "
            "the affected service, or what you are trying to fix."
        )

    if not tickets and not docs:
        return "I could not find relevant information in Jira or Confluence for this question."

    context_parts = [f"USER QUESTION:\n{user_query}\n"]

    if tickets:
        context_parts.append("JIRA TICKETS:")
        for t in tickets:
            context_parts.append(
                f"- {t.key} | {t.status} | {t.summary}\n"
                f"  Resolution: {t.resolution or 'N/A'}\n"
                f"  Details: {t.description[:800]}\n"
                f"  URL: {t.url}"
            )

    if docs:
        context_parts.append("CONFLUENCE PAGES:")
        for d in docs:
            context_parts.append(f"- {d.title}\n  Excerpt: {d.excerpt}\n  URL: {d.url}")

    prompt = "\n\n".join(context_parts) + "\n\nWrite the answer:"
    return ask(prompt, system=SYSTEM)
