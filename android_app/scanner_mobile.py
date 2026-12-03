import requests
from datetime import datetime
import json

HEADERS = [
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Permissions-Policy"
]

def scan(url):
    try:
        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "YAZAN-AI-BugHunter/1.0"}
        )

        findings = []

        for header in HEADERS:
            findings.append({
                "header": header,
                "status": (
                    "Present"
                    if header in response.headers
                    else "Missing"
                )
            })

        return {
            "target": url,
            "status_code": response.status_code,
            "scan_date": datetime.now().isoformat(),
            "findings": findings
        }

    except requests.RequestException as error:
        return {"error": str(error)}

def save_report(data):
    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
