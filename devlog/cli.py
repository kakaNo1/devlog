import argparse
import sys
from datetime import datetime

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from . import db, __version__

console = Console()


def cmd_add(args: argparse.Namespace) -> None:
    tags = [t.strip() for t in args.tags.split(",")] if args.tags else []
    entry = db.add_entry(args.content, tags, args.date)
    console.print(
        Panel.fit(
            f"[bold green]+[/] [{entry['date']}] {entry['content']}",
            title="Logged",
            border_style="green",
        )
    )


def cmd_list(args: argparse.Namespace) -> None:
    entries = db.list_entries(date=args.date, tag=args.tag, week=args.week, limit=args.limit)
    if not entries:
        console.print("[dim]No entries found.[/]")
        return

    table = Table(title="DevLog Entries", box=box.SIMPLE, show_header=True, header_style="bold cyan")
    table.add_column("ID", style="dim", width=5)
    table.add_column("Date", style="yellow", width=12)
    table.add_column("Content", style="white")
    table.add_column("Tags", style="green")

    for e in entries:
        tags = ", ".join(e["tags"]) if isinstance(e["tags"], str) else ", ".join(__import__("json").loads(e["tags"]))
        table.add_row(str(e["id"]), e["date"], e["content"], tags)

    console.print(table)


def cmd_search(args: argparse.Namespace) -> None:
    entries = db.search_entries(args.keyword, args.limit)
    if not entries:
        console.print(f"[dim]No entries matching '{args.keyword}'.[/]")
        return

    console.print(Panel(f"Results for '[bold]{args.keyword}[/]'", border_style="blue"))
    for e in entries:
        tags = ", ".join(__import__("json").loads(e["tags"]))
        console.print(f"  [dim]#{e['id']}[/] [yellow]{e['date']}[/] {e['content']}  [green]{tags}[/]")


def cmd_delete(args: argparse.Namespace) -> None:
    if db.delete_entry(args.id):
        console.print(f"[green]Deleted entry #{args.id}[/]")
    else:
        console.print(f"[red]Entry #{args.id} not found[/]")


def cmd_stats(args: argparse.Namespace) -> None:  # noqa: ARG001
    s = db.stats()
    console.print(Panel.fit("DevLog Stats", border_style="magenta"))
    console.print(f"  [bold]Total entries:[/] {s['total_entries']}")
    console.print(f"  [bold]Unique days:[/]   {s['total_days']}")
    console.print(f"  [bold]Current streak:[/] {s['current_streak']} days")
    if s["top_tags"]:
        console.print("\n  [bold]Top tags:[/]")
        for tag, count in s["top_tags"]:
            console.print(f"    [green]{tag}[/]: {count}")


def cmd_today(args: argparse.Namespace) -> None:  # noqa: ARG001
    today = datetime.now().strftime("%Y-%m-%d")
    entries = db.list_entries(date=today)
    if not entries:
        console.print("[dim]No entries yet today. Use 'devlog add <content>' to log something.[/]")
        return
    console.print(Panel.fit(f"Today's Log — {today}", border_style="green"))
    for e in entries:
        tags = ", ".join(__import__("json").loads(e["tags"]))
        console.print(f"  [dim]#{e['id']}[/] {e['content']}  [green]{tags}[/]")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="devlog",
        description="A simple CLI dev journal.",
    )
    parser.add_argument("--version", action="version", version=f"devlog {__version__}")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="Add a new log entry")
    p_add.add_argument("content", help="What you did")
    p_add.add_argument("-t", "--tags", help="Comma-separated tags")
    p_add.add_argument("-d", "--date", help="Date override (YYYY-MM-DD)")

    p_list = sub.add_parser("list", aliases=["ls"], help="List entries")
    p_list.add_argument("-d", "--date", help="Filter by date (YYYY-MM-DD)")
    p_list.add_argument("-t", "--tag", help="Filter by tag")
    p_list.add_argument("-w", "--week", action="store_true", help="Show this week's entries")
    p_list.add_argument("-n", "--limit", type=int, default=20, help="Max entries (default 20)")

    sub.add_parser("today", help="Show today's entries")

    p_search = sub.add_parser("search", aliases=["s"], help="Search entries by keyword")
    p_search.add_argument("keyword", help="Search keyword")
    p_search.add_argument("-n", "--limit", type=int, default=30, help="Max results")

    p_del = sub.add_parser("delete", aliases=["rm"], help="Delete an entry by ID")
    p_del.add_argument("id", type=int, help="Entry ID")

    sub.add_parser("stats", aliases=["st"], help="Show statistics")

    args = parser.parse_args()

    if args.command is None:
        cmd_today(args)
        return

    commands = {
        "add": cmd_add,
        "list": cmd_list,
        "ls": cmd_list,
        "today": cmd_today,
        "search": cmd_search,
        "s": cmd_search,
        "delete": cmd_delete,
        "rm": cmd_delete,
        "stats": cmd_stats,
        "st": cmd_stats,
    }
    commands[args.command](args)