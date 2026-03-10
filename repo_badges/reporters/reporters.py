from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from typing import List, Dict
import json
from repo_badges.core import BadgeInfo

class ConsoleReporter:
    """Rich console output."""
    def __init__(self):
        self.console = Console()

    def report(self, badges: List[BadgeInfo]):
        score = sum(1 for b in badges if b.earned) / len(badges) * 100
        self.console.print(f"\n[bold green]Repository Badge Report[/bold green]\n")
        self.console.print(f"Score: [bold yellow]{score:.0f}/100[/bold yellow]\n")

        self.console.print("[bold cyan]Badges earned:[/bold cyan]")
        for b in badges:
            if b.earned:
                self.console.print(f"  ✔ [green]{b.description}[/green]")

        warnings = [b for b in badges if not b.earned]
        if warnings:
            self.console.print("\n[bold yellow]Warnings / Missing:[/bold yellow]")
            for b in warnings:
                self.console.print(f"  ✖ [red]{b.description}[/red]")

class JSONReporter:
    """JSON output representation for pipes."""
    def report(self, badges: List[BadgeInfo]):
        data = {
            "score": sum(1 for b in badges if b.earned) / len(badges) * 100,
            "badges": [b.dict() for b in badges]
        }
        print(json.dumps(data, indent=2))
