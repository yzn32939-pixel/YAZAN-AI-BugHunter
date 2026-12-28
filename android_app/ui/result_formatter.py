def format_scan_results(data, risk_level, risk_points, report_message):
    findings = data.get("findings", [])
    present = sum(1 for item in findings if item.get("status") == "Present")
    missing = len(findings) - present

    risk_color = {
        "HIGH": "FF6666",
        "MEDIUM": "FFCC66",
        "LOW": "55DD88"
    }.get(risk_level, "FFFFFF")

    lines = [
        "[b][color=55DD88]SCAN COMPLETED[/color][/b]",
        "",
        "[b]SCAN INFORMATION[/b]",
        "TARGET: " + str(data.get("target", "")),
        "HTTP STATUS: " + str(data.get("status_code", "Unknown")),
        "TOTAL CHECKS: " + str(len(findings)),
        "",
        "[b][color=55DD88]PRESENT: " + str(present) + "[/color][/b]",
        "[b][color=FF6666]MISSING: " + str(missing) + "[/color][/b]",
        "",
        "[b]SECURITY RISK ASSESSMENT[/b]",
        "[b][color=" + risk_color + "]HEADER CONFIGURATION RISK: " + risk_level + "[/color][/b]",
        "RISK SCORE: " + str(risk_points) + "/10",
        "",
        "[b]SECURITY CHECK DETAILS[/b]",
        "--------------------------"
    ]

    if data.get("csp_report_only"):
        lines.extend([
            "",
            "[b]CSP REPORT-ONLY POLICY[/b]",
            "[color=FFCC66]DETECTED - MONITORING ONLY[/color]"
        ])

    quality_counts = {
        "Valid": 0,
        "Weak": 0,
        "Review": 0
    }

    for item in findings:
        quality = item.get("quality", "Review")
        if quality in quality_counts:
            quality_counts[quality] += 1

    lines.extend([
        "",
        "[b]HEADER QUALITY SUMMARY[/b]",
        "[color=55DD88]VALID: " + str(quality_counts["Valid"]) + "[/color]",
        "[color=FF6666]WEAK: " + str(quality_counts["Weak"]) + "[/color]",
        "[color=FFCC66]REVIEW: " + str(quality_counts["Review"]) + "[/color]",
        "",
        "[b]HEADER ASSESSMENT DETAILS[/b]"
    ])

    for item in findings:
        name = str(item.get("header", "Unknown"))
        status = item.get("status", "Unknown")
        quality = item.get("quality", "Review")
        details = item.get("details", "Manual review recommended.")
        value = item.get("value") or "(not present)"

        if status == "Missing":
            lines.append(
                "[color=FF6666][MISSING] NOT PRESENT[/color]  " + name
            )
        else:
            color = {
                "Valid": "55DD88",
                "Weak": "FF6666",
                "Review": "FFCC66"
            }.get(quality, "FFFFFF")

            lines.append(
                "[color=" + color + "][" + quality.upper() + "][/color]  " + name
            )

        lines.append("  " + str(details))
        lines.append("  ORIGINAL VALUE: " + str(value))

    lines.extend([
        "",
        "[color=55DD88]" + report_message + "[/color]"
        if report_message == "REPORT SAVED SUCCESSFULLY"
        else report_message
    ])

    return "\n".join(lines)
