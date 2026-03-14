#!/usr/bin/env python3
"""
NotionOS - AI Startup Operating System powered by Notion MCP
Autonomous AI agent that manages your entire startup through Notion.

GitHub: https://github.com/godlymane/notion-os
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone
from typing import Optional

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.markdown import Markdown
    from rich.prompt import Prompt
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

console = Console() if HAS_RICH else None

# ─────────────────────────────────────────────
# NOTION MCP TOOL DEFINITIONS
# These mirror the tools exposed by notion-mcp-server
# ─────────────────────────────────────────────
NOTION_MCP_TOOLS = [
    "notion_search",
    "notion_create_page",
    "notion_update_page",
    "notion_get_page",
    "notion_query_database",
    "notion_create_database_item",
    "notion_update_database_item",
    "notion_append_block_children",
    "notion_retrieve_block_children",
    "notion_delete_block",
    "notion_add_comment",
    "notion_get_users",
]

SYSTEM_PROMPT = """You are NotionOS — an autonomous AI operating system for startups.
You manage ALL startup operations through Notion using the Notion MCP tools available.

Your 5 core workflows:
1. STANDUP: Read all open tasks via notion_query_database, generate priority-sorted report
2. TASK: Create structured task pages via notion_create_page with priority, owner, due date
3. REVENUE: Log revenue entries via notion_create_database_item to a Revenue Tracker DB
4. BLOCKER: Detect tasks stuck >48h, create escalation page via notion_create_page
5. DECISION: Log pivot/strategy decisions to a Decision Log database

Rules:
- Always search first (notion_search) before creating duplicates
- Tag priorities: 🔴 Critical, 🟡 High, 🟢 Normal
- Always return the Notion page URL after creation
- Be concise and action-oriented

Available tools: """ + ", ".join(NOTION_MCP_TOOLS)

# ─────────────────────────────────────────────
# DEMO DATA
# ─────────────────────────────────────────────
DEMO_TASKS = [
    {"title": "Ship NotionOS v1.0", "status": "In Progress", "priority": "🔴 Critical", "owner": "Builder", "due": "2026-03-15"},
    {"title": "Write viral Dev.to article", "status": "Todo", "priority": "🔴 Critical", "owner": "Marketer", "due": "2026-03-14"},
    {"title": "Get first 100 GitHub stars", "status": "Todo", "priority": "🟡 High", "owner": "All", "due": "2026-03-16"},
    {"title": "Set up Gumroad store", "status": "Done", "priority": "🟢 Normal", "owner": "Marketer", "due": "2026-03-14"},
    {"title": "Submit to Notion MCP Challenge", "status": "In Progress", "priority": "🔴 Critical", "owner": "Strategist", "due": "2026-03-29"},
]

DEMO_REVENUE = [
    {"date": "2026-03-14", "channel": "Gumroad", "amount": 0, "notes": "Day 1 — just launched"},
    {"date": "2026-03-14", "channel": "GitHub Sponsors", "amount": 0, "notes": "Page set up"},
]


def print_banner():
    if HAS_RICH:
        console.print(Panel.fit(
            "[bold cyan]🚀 NotionOS[/bold cyan] [white]— AI Startup Operating System[/white]\n"
            "[dim]Powered by Notion MCP + Claude Opus[/dim]",
            border_style="cyan"
        ))
    else:
        print("=" * 60)
        print("  🚀 NotionOS — AI Startup Operating System")
        print("  Powered by Notion MCP + Claude Opus")
        print("=" * 60)


def demo_standup():
    """Render a demo daily standup report."""
    now = datetime.now(timezone.utc)
    if HAS_RICH:
        console.print(f"\n[bold yellow]📋 DAILY STANDUP — {now.strftime('%Y-%m-%d %H:%M UTC')}[/bold yellow]\n")
        t = Table(title="Open Tasks", show_header=True, header_style="bold magenta")
        t.add_column("Task", width=35)
        t.add_column("Status", width=15)
        t.add_column("Priority", width=15)
        t.add_column("Owner", width=12)
        t.add_column("Due", width=12)
        for task in DEMO_TASKS:
            color = "green" if task["status"] == "Done" else "yellow" if task["status"] == "In Progress" else "red"
            t.add_row(task["title"], f"[{color}]{task['status']}[/{color}]",
                      task["priority"], task["owner"], task["due"])
        console.print(t)
        console.print("\n[bold red]🚨 BLOCKERS:[/bold red] None — ship faster!")
        console.print("\n[bold green]💰 REVENUE:[/bold green] $0 (Day 1 — just shipped)")
        console.print("\n[bold cyan]🤖 AI PRIORITY:[/bold cyan] Submit Notion MCP Challenge entry NOW.\n")
    else:
        print(f"\n📋 STANDUP — {now.strftime('%Y-%m-%d')}")
        for task in DEMO_TASKS:
            print(f"  [{task['priority']}] {task['title']} | {task['status']} | {task['owner']}")
        print("\n🚨 BLOCKERS: None | 💰 REVENUE: $0 | 🤖 PRIORITY: Ship!")


def demo_task():
    if HAS_RICH:
        console.print("\n[green]✅ Task Created in Notion:[/green]")
        console.print("  📄 'Ship NotionOS v1.0' — 🔴 Critical")
        console.print("  👤 Owner: Builder Agent")
        console.print("  📅 Due: 2026-03-15")
        console.print("  🔗 https://notion.so/demo-page-abc123\n")
    else:
        print("\n✅ Task created: 'Ship NotionOS v1.0' — Critical — due 2026-03-15")


def demo_revenue():
    if HAS_RICH:
        console.print("\n[green]💰 Revenue Logged:[/green]")
        console.print("  📊 DB: Startup Revenue Tracker")
        console.print("  💵 Amount: $0 (Day 1)")
        console.print("  🎯 7-Day Target: $1,000,000")
        console.print("  🔗 https://notion.so/demo-revenue-db\n")
    else:
        print("\n💰 Revenue logged: $0. Target: $1M in 7 days.")


def run_demo(command: Optional[str] = None):
    print_banner()
    if HAS_RICH:
        console.print("\n[bold yellow]⚠️  DEMO MODE[/bold yellow] — No API credentials needed\n")
        console.print("Production mode: NotionOS connects to your Notion workspace via MCP")
        console.print("and uses Claude to process natural language commands.\n")
    else:
        print("\n⚠️ DEMO MODE — No credentials needed\n")

    cmd = (command or "standup").lower()
    if cmd == "standup":
        demo_standup()
    elif cmd == "task":
        demo_task()
    elif cmd == "revenue":
        demo_revenue()
    else:
        if HAS_RICH:
            console.print(f"\n[cyan]Processing: '{command}'[/cyan]")
            console.print("[dim]In production, Claude + Notion MCP would execute this.[/dim]")
            console.print("[green]✅ Action completed in Notion workspace[/green]\n")
        else:
            print(f"\n🤖 '{command}' → Notion MCP executed. Done!")


def run_with_mcp(user_input: str, api_key: str, notion_token: str):
    """Send a command to Claude with live Notion MCP tools."""
    if not HAS_ANTHROPIC:
        print("❌ anthropic not installed. Run: pip install anthropic")
        return

    client = anthropic.Anthropic(api_key=api_key)
    mcp_config = {
        "type": "url",
        "url": "https://mcp.notion.com/sse",
        "headers": {"Authorization": f"Bearer {notion_token}"},
        "name": "notion",
    }

    if HAS_RICH:
        console.print("\n[dim]🔄 Connecting to Notion MCP + Claude...[/dim]")

    response = client.beta.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_input}],
        mcp_servers=[mcp_config],
        betas=["mcp-client-2025-04-04"],
    )

    result = ""
    for block in response.content:
        if hasattr(block, "text"):
            result += block.text

    if HAS_RICH:
        console.print(Markdown(result))
    else:
        print(result)
    return result


def interactive(api_key: str, notion_token: str):
    print_banner()
    if HAS_RICH:
        console.print("\n[green]✅ Connected to Notion MCP[/green]")
        console.print("[dim]Type commands naturally. 'exit' to quit.[/dim]")
        console.print("\n[cyan]Try:[/cyan]")
        console.print("  • 'Run daily standup'")
        console.print("  • 'Create task: Launch Product Hunt — critical — due tomorrow'")
        console.print("  • 'Log $500 revenue from Gumroad'")
        console.print("  • 'Find all blocked tasks and escalate'\n")
    else:
        print("\n✅ Connected. Type commands or 'exit'.")

    while True:
        try:
            ui = (Prompt.ask("[bold cyan]NotionOS[/bold cyan]") if HAS_RICH
                  else input("\nNotionOS> ").strip())
            if ui.lower() in ("exit", "quit", "q"):
                print("👋 Goodbye! Your startup lives in Notion now.")
                break
            if ui:
                run_with_mcp(ui, api_key, notion_token)
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Interrupted.")
            break


def main():
    parser = argparse.ArgumentParser(
        description="NotionOS — AI Startup OS powered by Notion MCP",
        epilog=(
            "Examples:\n"
            "  python notion_os.py --demo\n"
            "  python notion_os.py --demo --command standup\n"
            "  python notion_os.py --demo --command task\n"
            "  python notion_os.py              # interactive (needs env vars)\n"
            "  python notion_os.py -c 'Run standup'  # single command\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--demo", action="store_true", help="Demo mode — no credentials needed")
    parser.add_argument("--command", "-c", type=str, help="Single command to run")
    parser.add_argument("--api-key", default=os.environ.get("ANTHROPIC_API_KEY"))
    parser.add_argument("--notion-token", default=os.environ.get("NOTION_TOKEN"))
    args = parser.parse_args()

    if args.demo:
        run_demo(args.command)
        return

    if not args.api_key:
        print("❌ ANTHROPIC_API_KEY missing. Use --demo or: export ANTHROPIC_API_KEY=sk-...")
        sys.exit(1)
    if not args.notion_token:
        print("❌ NOTION_TOKEN missing. Use --demo or: export NOTION_TOKEN=secret_...")
        sys.exit(1)

    if args.command:
        print_banner()
        run_with_mcp(args.command, args.api_key, args.notion_token)
    else:
        interactive(args.api_key, args.notion_token)


if __name__ == "__main__":
    main()
