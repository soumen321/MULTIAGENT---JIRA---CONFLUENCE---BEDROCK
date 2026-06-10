#!/usr/bin/env python
"""AWS Lambda handler."""

from mangum import Mangum

from jira_confluence_agent.api.app import app

handler = Mangum(app, lifespan="off")
