"""Small Jira Cloud client shared by the chapter 17 Jira-driven agents.

Config comes from .env (same names as chapter 07):
    JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN
"""
import os
import re

import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL", "https://bugzz.atlassian.net").rstrip("/")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
TIMEOUT = 20
MAX_TICKETS = 50

# VWO-146, or a browse URL that ends in one
ISSUE_KEY_RE = re.compile(r"\b([A-Z][A-Z0-9_]+-\d+)\b")


class JiraError(Exception):
    """Raised with a message that is safe to show in the UI."""


def adf_to_text(node) -> str:
    """Jira Cloud returns the description as ADF (JSON). Flatten it to plain text."""
    if node is None:
        return ""
    if isinstance(node, list):
        return "".join(adf_to_text(n) for n in node)

    kind = node.get("type")
    if kind == "text":
        return node.get("text", "")
    if kind == "hardBreak":
        return "\n"

    inner = adf_to_text(node.get("content", []))
    if kind == "listItem":
        return f"- {inner.strip()}\n"
    if kind in ("paragraph", "heading", "codeBlock", "blockquote"):
        return inner + "\n"
    return inner


def _get(path: str, params: dict | None = None) -> dict:
    if not (JIRA_EMAIL and JIRA_API_TOKEN):
        raise JiraError("Set JIRA_EMAIL and JIRA_API_TOKEN in .env first.")
    try:
        resp = requests.get(
            f"{JIRA_URL}{path}",
            auth=(JIRA_EMAIL, JIRA_API_TOKEN),
            headers={"Accept": "application/json"},
            params=params,
            timeout=TIMEOUT,
        )
    except requests.RequestException as exc:
        raise JiraError(f"Cannot reach Jira at {JIRA_URL}: {exc}") from exc

    if resp.status_code == 401:
        raise JiraError("Jira 401: the API token is invalid or expired. "
                        "Create a new one at id.atlassian.com and update JIRA_API_TOKEN.")
    if resp.status_code == 400:
        msgs = resp.json().get("errorMessages", []) if resp.headers.get(
            "Content-Type", "").startswith("application/json") else []
        raise JiraError("Jira rejected the query: " + ("; ".join(msgs) or resp.text[:200]))
    if resp.status_code == 404:
        # A bad token also lands here: Jira answers as an anonymous user.
        raise JiraError("Jira 404: not found, or this account cannot see it. "
                        "If the ticket exists, check JIRA_API_TOKEN (a bad token also gives 404).")
    if not resp.ok:
        raise JiraError(f"Jira error {resp.status_code}: {resp.text[:200]}")
    return resp.json()


def _to_ticket(issue: dict) -> dict:
    fields = issue["fields"]
    key = issue["key"]
    description = adf_to_text(fields.get("description")).strip()
    return {
        "key": key,
        "summary": fields.get("summary", ""),
        "url": f"{JIRA_URL}/browse/{key}",
        "description": description,
    }


def fetch_issue(key: str) -> dict:
    return _to_ticket(_get(f"/rest/api/3/issue/{key}", {"fields": "summary,description"}))


def search_jql(jql: str) -> list[dict]:
    """Run a JQL search. Follows nextPageToken, capped at MAX_TICKETS."""
    tickets, token = [], None
    while len(tickets) < MAX_TICKETS:
        params = {"jql": jql, "fields": "summary,description",
                  "maxResults": min(50, MAX_TICKETS - len(tickets))}
        if token:
            params["nextPageToken"] = token
        data = _get("/rest/api/3/search/jql", params)
        tickets += [_to_ticket(i) for i in data.get("issues", [])]
        token = data.get("nextPageToken")
        if data.get("isLast", True) or not token:
            break
    return tickets


def resolve_input(text: str) -> list[dict]:
    """Accept either a list of keys / browse URLs, or a JQL query.

    "VWO-146, VWO-147"                      -> those two tickets
    "https://x.atlassian.net/browse/VWO-1"  -> that ticket
    "project = VWO AND labels = e2e"        -> JQL search
    """
    text = text.strip()
    if not text:
        raise JiraError("Enter Jira keys, browse URLs, or a JQL query.")

    tokens = [t for t in re.split(r"[\s,]+", text) if t]
    if all(ISSUE_KEY_RE.search(t) for t in tokens):
        keys = list(dict.fromkeys(ISSUE_KEY_RE.search(t).group(1) for t in tokens))
        return [fetch_issue(k) for k in keys]

    tickets = search_jql(text)
    if not tickets:
        raise JiraError("The JQL query matched no tickets.")
    return tickets


def ticket_to_markdown(ticket: dict) -> str:
    return (
        f"# {ticket['key']}: {ticket['summary']}\n\n"
        f"Source: {ticket['url']}\n\n"
        f"{ticket['description']}\n"
    )
