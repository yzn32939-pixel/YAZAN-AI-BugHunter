import json
import ssl
import certifi
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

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
        context = ssl.create_default_context(cafile=certifi.where())

        request = Request(
            url,
            headers={"User-Agent": "YAZAN-AI-BugHunter/1.0"}
        )

        with urlopen(request, timeout=15, context=context) as response:
            findings = []

            for header in HEADERS:
                findings.append({
                    "header": header,
                    "status": "Present" if header in response.headers else "Missing"
                })

            return {
                "target": url,
                "status_code": response.status,
                "scan_date": datetime.now().isoformat(),
                "findings": findings,
                "csp_report_only": response.headers.get(
                    "Content-Security-Policy-Report-Only"
                )
            }

    except (URLError, HTTPError, ValueError, OSError) as error:
        return {"error": str(error)}


def save_report(data):
    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

