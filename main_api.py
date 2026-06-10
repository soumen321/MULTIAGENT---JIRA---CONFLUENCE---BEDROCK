#!/usr/bin/env python
"""Start FastAPI server."""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("jira_confluence_agent.api.app:app", host="0.0.0.0", port=8080, reload=True)
