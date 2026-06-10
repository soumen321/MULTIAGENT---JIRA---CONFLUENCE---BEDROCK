import re

import httpx

from jira_confluence_agent.models import JiraTicket
from jira_confluence_agent.settings import Settings, get_settings
from jira_confluence_agent.tools.atlassian_client import AtlassianClient

ISSUE_KEY_RE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


class JiraClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._api = AtlassianClient(self._settings)

    def get_issue(self, key: str) -> JiraTicket | None:
        try:
            data = self._api.get_json(
                f"/rest/api/3/issue/{key}",
                params={"fields": "summary,status,description,resolution"},
            )
        except httpx.HTTPStatusError:
            return None
        return self._map(data)

    def search(self, terms: list[str]) -> list[JiraTicket]:
        if not terms:
            return []

        text = " ".join(terms[:3]).replace('"', "")
        jql = (
            f'project = {self._settings.jira_project_key} AND '
            f'(summary ~ "{text}" OR text ~ "{text}") ORDER BY updated DESC'
        )
        try:
            data = self._api.get_json(
                "/rest/api/3/search/jql",
                params={
                    "jql": jql,
                    "maxResults": self._settings.max_jira_results,
                    "fields": "summary,status,description,resolution",
                },
            )
        except httpx.HTTPStatusError:
            return []

        return [self._map(issue) for issue in data.get("issues", [])]

    def _map(self, issue: dict) -> JiraTicket:
        fields = issue.get("fields", {})
        key = issue.get("key", "")
        base = self._settings.atlassian_base_url.rstrip("/")
        return JiraTicket(
            key=key,
            summary=fields.get("summary", ""),
            status=fields.get("status", {}).get("name", ""),
            description=AtlassianClient.adf_to_text(fields.get("description")).strip()[:1500],
            url=f"{base}/browse/{key}",
            resolution=(fields.get("resolution") or {}).get("name"),
        )
