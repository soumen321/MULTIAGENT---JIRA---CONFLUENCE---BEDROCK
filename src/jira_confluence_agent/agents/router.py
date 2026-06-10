"""Agent 1 — Router: user query → system plan (Titan)."""

from jira_confluence_agent.llm import ask_json
from jira_confluence_agent.models import RouterPlan
from jira_confluence_agent.tools.jira import ISSUE_KEY_RE

SYSTEM = """You are a router agent. Convert the user question into a JSON plan.

Output ONLY valid JSON with these fields:
- need_jira (boolean): true if user asks about tickets, bugs, incidents, status, or mentions a Jira key
- need_confluence (boolean): true if user asks how-to, runbook, documentation, solution, or troubleshooting steps
- jira_keys (array of strings): explicit Jira keys found, e.g. ["PROJ-123"]
- search_terms (array of strings): 2-5 focused keywords for search (no filler words)
- reasoning (string): one short sentence

Rules:
- If the question is too vague (no symptom, no product, no ticket), set both needs to false and explain in reasoning.
- Never invent Jira keys.
"""


def run_router(user_query: str) -> RouterPlan:
    # Fast path: extract Jira keys without LLM
    keys = ISSUE_KEY_RE.findall(user_query)

    try:
        plan = RouterPlan.model_validate(ask_json(f"User question:\n{user_query}", system=SYSTEM))
    except Exception:
        # Fallback if Titan JSON fails
        plan = RouterPlan(
            need_jira=bool(keys),
            need_confluence=not keys,
            jira_keys=keys,
            search_terms=[w for w in user_query.split() if len(w) > 3][:5],
            reasoning="fallback routing",
        )

    for key in keys:
        if key not in plan.jira_keys:
            plan.jira_keys.append(key)
    if plan.jira_keys:
        plan.need_jira = True

    return plan
