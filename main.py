#!/usr/bin/env python
"""Local test — run a query without starting HTTP server."""

import argparse
import json
import sys

from jira_confluence_agent.service import AgentService


def main() -> int:
    parser = argparse.ArgumentParser(description="Jira + Confluence agent (local)")
    parser.add_argument("query", nargs="?", help="Your question")
    parser.add_argument("--json", action="store_true", help="Print full JSON")
    parser.add_argument("-i", "--interactive", action="store_true")
    args = parser.parse_args()

    service = AgentService()

    if args.interactive:
        print("Interactive mode. Type 'exit' to quit.\n")
        while True:
            try:
                q = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                return 0
            if not q or q.lower() in {"exit", "quit"}:
                return 0
            print(f"\nAgent: {service.query(q).answer}\n")
        return 0

    if not args.query:
        print("Usage: python main.py \"your question\"", file=sys.stderr)
        return 1

    try:
        result = service.query(args.query)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result.model_dump(), indent=2))
    else:
        print(result.answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
