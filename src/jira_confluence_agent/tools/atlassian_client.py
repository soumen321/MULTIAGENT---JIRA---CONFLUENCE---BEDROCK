from typing import Any

import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from jira_confluence_agent.settings import Settings


def _should_retry(exc: BaseException) -> bool:
    """Retry only on server errors and network issues — not 4xx client errors."""
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code >= 500
    return isinstance(exc, (httpx.TimeoutException, httpx.NetworkError))


class AtlassianClient:
    def __init__(self, settings: Settings) -> None:
        self._base_url = settings.atlassian_base_url.rstrip("/")
        self._auth = (settings.atlassian_email, settings.atlassian_api_token)

    @retry(
        retry=retry_if_exception(_should_retry),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        reraise=True,
    )
    def get_json(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self._base_url}{path}"
        with httpx.Client(auth=self._auth, timeout=30.0) as client:
            response = client.get(url, params=params)
            try:
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                detail = exc.response.text[:300]
                raise httpx.HTTPStatusError(
                    f"{exc.response.status_code} {exc.request.method} {url}: {detail}",
                    request=exc.request,
                    response=exc.response,
                ) from exc
            return response.json()

    @staticmethod
    def adf_to_text(node: Any) -> str:
        if node is None:
            return ""
        if isinstance(node, str):
            return node
        if isinstance(node, list):
            return "\n".join(filter(None, (AtlassianClient.adf_to_text(i) for i in node)))
        if not isinstance(node, dict):
            return str(node)
        if node.get("type") == "text":
            return node.get("text", "")
        text = AtlassianClient.adf_to_text(node.get("content", []))
        return text + ("\n" if node.get("type") in {"paragraph", "heading"} else "")
