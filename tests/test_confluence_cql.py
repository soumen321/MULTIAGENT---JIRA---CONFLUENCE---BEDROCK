from jira_confluence_agent.tools.confluence import build_cql


def test_build_cql_joins_terms():
    cql = build_cql(["EC2", "instance", "accessible"], "ITSP")
    assert cql == 'text ~ "EC2 instance accessible" AND space = ITSP'
    assert '("EC2" OR' not in cql
