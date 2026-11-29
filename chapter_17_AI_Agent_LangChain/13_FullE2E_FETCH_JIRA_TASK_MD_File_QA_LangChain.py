import asyncio
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from playwright_tools import PLAYWRIGHT_TOOLS
from pathlib import Path
import os
import requests

load_dotenv()

# The .env calls the key DEEPSEEK_API, but the SDK looks for DEEPSEEK_API_KEY,
# so it has to be passed in explicitly.
llm = ChatDeepSeek(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
    api_key=os.getenv("DEEPSEEK_API"),
    temperature=0,
)

SYSTEM_PROMPT="""
You are an end-to-end automation testing agent that controls a real browser
using Playwright.

Rules:
1. Always call launch_browser FIRST, before any other action.
2. Call snapshot_page whenever you land on a new page. It returns every role and
   name on that page, so you never have to guess a selector.
3. Prefer click_by_role and type_by_label over raw CSS. This app also exposes
   stable [data-test="..."] attributes if you need a CSS selector.
4. Verify as you go with assert_visible and assert_text_contains. Do not assume
   a step worked because the previous tool call returned no error.
5. Never invent a value you were not given, and never report a price you did not
   actually read off the page.
6. Before closing, call get_console_errors and take_screenshot.
7. Report every step, every assertion with its PASS/FAIL, and one final verdict:
   TEST PASSED or TEST FAILED."""


# ---------- Fetch the TASK from Jira ----------
# Same Jira config as chapter 07: JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN in .env
JIRA_URL = os.getenv("JIRA_URL", "https://bugzz.atlassian.net").rstrip("/")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_ISSUE_KEY = os.getenv("JIRA_ISSUE_KEY", "VWO-146")
TASK_MD_FILE = Path(__file__).parent / f"{JIRA_ISSUE_KEY}.md"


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


def fetch_jira_task(issue_key: str) -> str:
    """GET the ticket, save it as a markdown file, and return the markdown."""
    if not (JIRA_EMAIL and JIRA_API_TOKEN):
        raise SystemExit("Set JIRA_EMAIL and JIRA_API_TOKEN in .env first.")

    resp = requests.get(
        f"{JIRA_URL}/rest/api/3/issue/{issue_key}",
        auth=(JIRA_EMAIL, JIRA_API_TOKEN),
        headers={"Accept": "application/json"},
        params={"fields": "summary,description"},
        timeout=20,
    )
    if resp.status_code == 401:
        raise SystemExit("Jira 401: the API token is invalid or expired. "
                         "Create a new one at id.atlassian.com and update JIRA_API_TOKEN.")
    if resp.status_code == 404:
        raise SystemExit(f"Jira 404: {issue_key} does not exist or this account cannot see it.")
    resp.raise_for_status()

    fields = resp.json()["fields"]
    markdown = (
        f"# {issue_key}: {fields['summary']}\n\n"
        f"Source: {JIRA_URL}/browse/{issue_key}\n\n"
        f"{adf_to_text(fields.get('description')).strip()}\n\n"
        "Report a PASS or FAIL for every VERIFY step above, then the final verdict.\n"
    )
    TASK_MD_FILE.write_text(markdown)
    print(f"Saved Jira task to {TASK_MD_FILE.name}")
    return markdown


async def main():
    TASK = fetch_jira_task(JIRA_ISSUE_KEY)
    print(TASK)

    agent = create_agent(
        model=llm,
        tools=PLAYWRIGHT_TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )

    # Playwright's async API needs ainvoke: every tool call runs on the same event loop
    result = await agent.ainvoke({"messages": [{"role": "user", "content": TASK}]})

    # Show each tool call and what the browser answered
    print("\n===== Steps taken =====")
    for msg in result["messages"]:
        if msg.type == "ai" and msg.tool_calls:
            for call in msg.tool_calls:
                print(f"-> {call['name']}({call['args']})")
        elif msg.type == "tool":
            print(f"   {msg.content}")

    print("\n===== Final Result =====")
    print(result["messages"][-1].text)   # .text joins the reply's text blocks


asyncio.run(main())