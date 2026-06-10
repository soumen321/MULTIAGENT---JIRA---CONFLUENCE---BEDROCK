import re

import httpx

from jira_confluence_agent.models import ConfluenceDoc
from jira_confluence_agent.settings import Settings, get_settings
from jira_confluence_agent.tools.atlassian_client import AtlassianClient


def build_cql(terms: list[str], space_key: str) -> str:
    """Build valid Confluence CQL. Invalid OR-inside-text syntax causes HTTP 400."""
    space = space_key.strip().strip('"')
    if not terms:
        return f"space = {space}"

    # Join keywords into one phrase — reliable and matches Confluence CQL parser.
    phrase = " ".join(terms[:4]).replace('"', "")
    return f'text ~ "{phrase}" AND space = {space}'


class ConfluenceClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._api = AtlassianClient(self._settings)

    def search(self, terms: list[str]) -> list[ConfluenceDoc]:
        if not terms:
            return []

        space = self._settings.confluence_space_key
        cql = build_cql(terms, space)

        try:
            data = self._api.get_json(
                "/wiki/rest/api/content/search",
                params={"cql": cql, "limit": self._settings.max_confluence_results, "expand": "body.storage"},
            )
        except httpx.HTTPStatusError:
            # Don't fail the whole pipeline if Confluence search has a bad query.
            return []

        docs = []
        base = self._settings.atlassian_base_url.rstrip("/")
        for item in data.get("results", []):
            body = item.get("body", {}).get("storage", {}).get("value", "")
            text = _strip_html(body)
            page_id = str(item.get("id", ""))
            space_key = item.get("space", {}).get("key", space)
            docs.append(
                ConfluenceDoc(
                    id=page_id,
                    title=item.get("title", ""),
                    excerpt=text[:400],
                    url=f"{base}/wiki/spaces/{space_key}/pages/{page_id}",
                )
            )
        return docs


def _strip_html(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()
