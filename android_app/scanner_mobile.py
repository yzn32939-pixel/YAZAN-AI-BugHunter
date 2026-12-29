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


def assess_permissions_policy(value):
    known_features = {
        "accelerometer", "ambient-light-sensor", "autoplay", "battery",
        "camera", "clipboard-read", "clipboard-write", "display-capture",
        "encrypted-media", "fullscreen", "gamepad", "geolocation",
        "gyroscope", "hid", "idle-detection", "keyboard-map", "magnetometer",
        "microphone", "midi", "payment", "picture-in-picture",
        "publickey-credentials-get", "screen-wake-lock", "serial",
        "speaker-selection", "sync-xhr", "usb", "web-share",
        "window-management", "xr-spatial-tracking"
    }
    directives = [item.strip() for item in value.split(',') if item.strip()]
    if not directives:
        return "Present", "Weak", "Empty or invalid Permissions-Policy."

    results = []
    seen_features = set()
    for directive in directives:
        if '=' not in directive:
            return "Present", "Weak", "Malformed Permissions-Policy directive."
        feature, allowlist = directive.split('=', 1)
        feature = feature.strip()
        allowlist = allowlist.strip()
        if feature in seen_features:
            return "Present", "Weak", "Duplicate feature directive detected."
        seen_features.add(feature)
        if not feature or not allowlist.startswith('(') or not allowlist.endswith(')'):
            return "Present", "Weak", "Malformed Permissions-Policy directive."
        if feature not in known_features:
            return "Present", "Review", "Unknown feature directive: " + feature
        allowed_items = allowlist[1:-1].strip()
        if not allowed_items:
            if allowlist == '()':
                results.append("disabled")
                continue
            return "Present", "Weak", "Malformed empty allowlist."
        if '*' in allowed_items:
            return "Present", "Weak", "A feature is allowed for all origins."
        else:
            results.append("review")

    if all(item == "disabled" for item in results):
        return "Present", "Valid", "All listed features are disabled."
    return "Present", "Review", "Feature allowlists need manual review."


def assess_header(header, value):
    if not value:
        return "Missing", "N/A", "Header is not present."

    value = value.strip()
    lower = value.lower()

    if header == "Content-Security-Policy":
        directives = {}

        for part in lower.split(";"):
            tokens = part.strip().split()
            if tokens:
                name = tokens[0]
                if name not in directives:
                    directives[name] = tokens[1:]

        issues = []
        weak = False

        if "unsafe-inline" in lower or "unsafe-eval" in lower:
            issues.append("Unsafe script directive detected.")
            weak = True

        source_directives = {
            "default-src", "script-src", "style-src",
            "img-src", "connect-src", "font-src",
            "object-src", "media-src", "frame-src",
            "child-src", "worker-src", "manifest-src",
            "prefetch-src"
        }

        for name in source_directives:
            if "*" in directives.get(name, []):
                issues.append("Unrestricted wildcard source in " + name + ".")
                weak = True

        if "object-src" not in directives:
            issues.append("object-src directive is missing.")
            weak = True
        elif directives["object-src"] != ["'none'"]:
            weak = True
            issues.append("object-src is not restricted to 'none'.")

        if "base-uri" not in directives:
            issues.append("base-uri directive is missing.")
            weak = True
        elif "*" in directives["base-uri"]:
            issues.append("base-uri allows an unrestricted wildcard.")
            weak = True
            weak = True

        if weak:
            quality = "Weak"
        else:
            quality = "Review"

        if not issues:
            issues.append("Policy exists; manual security review is recommended.")

        return "Present", quality, " ".join(issues)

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
        return assess_permissions_policy(value)

    return "Present", "Review", "Manual review recommended."


def scan(url):
    try:
        context = ssl.create_default_context(cafile=certifi.where())

        request = Request(
            url,
            headers={"User-Agent": "YAZAN-AI-BugHunter/1.0"}
        )

        try:
            response = urlopen(request, timeout=15, context=context)
        except HTTPError as error:
            response = error

        with response:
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
                "final_url": response.geturl(),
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
