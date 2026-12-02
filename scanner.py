

import requests
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table

console = Console()

HEADERS = [
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Permissions-Policy"
]

def scan(url):
    findings = []

    try:
        response = requests.get(
            url,
            timeout=15,
            allow_redirects=False,
            headers={"User-Agent": "YAZAN-AI-BugHunter/1.0"}
        )

        table = Table(title="YAZAN AI Security Scan")
        table.add_column("Header")
        table.add_column("Result")

        for header in HEADERS:
            if header in response.headers:
                table.add_row(header, "[green]Present[/green]")
            else:
                table.add_row(header, "[yellow]Missing[/yellow]")

                findings.append({
                    "title": "Missing Security Header",
                    "header": header,
                    "severity": "Informational",
                    "verified": False
                })

        console.print(table)

        return {
            "target": url,
            "status_code": response.status_code,
            "scan_date": datetime.now().isoformat(),
            "findings": findings
        }

    except requests.RequestException as error:
        console.print(f"[red]Error: {error}[/red]")
        return None

def save_report(data):
    if data is None:
        return

    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    console.print("[green]Report saved: report.json[/green]")	
