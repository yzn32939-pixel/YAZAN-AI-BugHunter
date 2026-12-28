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


def assess_header(header, value):
    if not value:
        return "Missing", "N/A", "Header is not present."

    value = value.strip()
    lower = value.lower()

    if header == "Content-Security-Policy":
        if "unsafe-inline" in lower or "unsafe-eval" in lower:
            return "Present", "Weak", "Contains an unsafe script directive; review the policy."
        if "*" in value:
            return "Present", "Review", "Wildcard source detected; review allowed sources."
        return "Present", "Review", "Policy exists, but its security cannot be fully verified automatically."

    if header == "Strict-Transport-Security":
        max_age = None
        for directive in lower.split(";"):
            directive = directive.strip()
            if directive.startswith("max-age="):
                try:
                    max_age = int(directive.split("=", 1)[1].strip())
                except ValueError:
                    pass

        if max_age is None or max_age <= 0:
            return "Present", "Weak", "Missing a valid positive max-age."
        if max_age < 15552000:
            return "Present", "Weak", "max-age is shorter than six months."
        return "Present", "Valid", "A positive max-age of at least six months is configured."

    if header == "X-Content-Type-Options":
        if lower == "nosniff":
            return "Present", "Valid", "Value is nosniff."
        return "Present", "Weak", "Expected value: nosniff."

    if header == "X-Frame-Options":
        if lower in ("deny", "sameorigin"):
            return "Present", "Valid", "Recognized frame protection value."
        return "Present", "Weak", "Expected value: DENY or SAMEORIGIN."

    if header == "Referrer-Policy":
        valid_values = {
            "no-referrer",
            "no-referrer-when-downgrade",
            "origin",
            "origin-when-cross-origin",
            "same-origin",
            "strict-origin",
            "strict-origin-when-cross-origin",
            "unsafe-url"
        }
        if lower in valid_values:
            if lower in ("unsafe-url", "no-referrer-when-downgrade"):
                return "Present", "Weak", "This policy may expose more referrer information than recommended."
            return "Present", "Valid", "Recognized Referrer-Policy value."
        return "Present", "Weak", "Unrecognized or unsupported policy value."

    if header == "Permissions-Policy":
        return "Present", "Review", "Policy exists; individual feature restrictions need review."

    return "Present", "Review", "Manual review recommended."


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
                value = response.headers.get(header)
                status, quality, details = assess_header(header, value)

                findings.append({
                    "header": header,
                    "status": status,
                    "quality": quality,
                    "details": details,
                    "value": value or ""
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
