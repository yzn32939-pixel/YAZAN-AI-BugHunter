import textwrap


def create_pdf(data, risk_level, risk_score):
    findings = data.get("findings", [])
    present = sum(1 for x in findings if x.get("status") == "Present")
    missing = len(findings) - present

    quality_counts = {"Valid": 0, "Weak": 0, "Review": 0}
    for item in findings:
        quality = item.get("quality", "Review")
        if quality in quality_counts:
            quality_counts[quality] += 1

    lines = [
        "YAZAN AI BUG HUNTER",
        "WEBSITE SECURITY SCAN REPORT",
        "",
        "SCAN INFORMATION",
        "Target: " + str(data.get("target", "")),
        "HTTP Status: " + str(data.get("status_code", "Unknown")),
        "Scan Date: " + str(data.get("scan_date", "Unknown")),
        "Total Checks: " + str(len(findings)),
        "Present: " + str(present),
        "Missing: " + str(missing),
        "",
        "SECURITY RISK ASSESSMENT",
        "Header Configuration Risk: " + str(risk_level),
        "Risk Score: " + str(risk_score) + "/10",
        "",
        "HEADER QUALITY SUMMARY",
        "Valid: " + str(quality_counts["Valid"]),
        "Weak: " + str(quality_counts["Weak"]),
        "Review: " + str(quality_counts["Review"]),
        "",
        "HEADER ASSESSMENT DETAILS",
    ]

    recommendations = {
        "content-security-policy": (
            "Review CSP directives. Avoid unsafe-inline and unsafe-eval "
            "where possible, and restrict sources to trusted origins."
        ),
        "strict-transport-security": (
            "Use a suitable positive max-age. Consider includeSubDomains "
            "only after confirming all subdomains support HTTPS."
        ),
        "x-content-type-options": (
            "Set X-Content-Type-Options to nosniff."
        ),
        "x-frame-options": (
            "Use DENY or SAMEORIGIN, or configure CSP frame-ancestors."
        ),
        "referrer-policy": (
            "Consider strict-origin-when-cross-origin or no-referrer."
        ),
        "permissions-policy": (
            "Review browser features and restrict features the site does not need."
        ),
    }

    for item in findings:
        header = str(item.get("header", "Unknown"))
        status = str(item.get("status", "Unknown"))
        quality = str(item.get("quality", "Review"))
        value = item.get("value", item.get("original_value", ""))
        details = str(item.get("details", ""))

        lines.extend([
            "",
            header,
            "Status: " + status,
            "Quality: " + quality,
            "Original Value: " + str(value or "Not provided"),
            "Analysis: " + (details or "No additional details.")
        ])

    needs_recommendations = []

    for item in findings:
        header = str(item.get("header", "Unknown"))
        status = str(item.get("status", "Unknown"))
        quality = str(item.get("quality", "Review"))
        details = str(item.get("details", ""))
        lower_details = details.lower()

        if status == "Missing" or quality == "Weak":
            needs_recommendations.append(item)
        elif (
            header.lower().strip() == "content-security-policy"
            and any(word in lower_details for word in (
                "wildcard", "object-src", "base-uri"
            ))
        ):
            needs_recommendations.append(item)

    if needs_recommendations:
        lines.extend(["", "RECOMMENDED FIXES"])

        for item in needs_recommendations:
            header = str(item.get("header", "Unknown"))
            details = str(item.get("details", ""))
            lower_details = details.lower()

            lines.append(header + ":")

            if header.lower().strip() == "content-security-policy":
                if "unsafe script directive" in lower_details:
                    lines.append(
                        "- Replace unsafe-inline/unsafe-eval with "
                        "nonces or hashes where possible."
                    )

                if "wildcard" in lower_details:
                    lines.append(
                        "- Replace unrestricted wildcard sources "
                        "with trusted, specific origins."
                    )

                if "object-src" in lower_details:
                    lines.append(
                        "- Configure object-src 'none' if embedded "
                        "objects are not required."
                    )

                if "base-uri" in lower_details:
                    lines.append(
                        "- Configure base-uri 'self' or 'none' "
                        "according to application requirements."
                    )

                if not any(word in lower_details for word in (
                    "unsafe script", "wildcard", "object-src", "base-uri"
                )):
                    lines.append(
                        "- Review CSP directives and restrict sources "
                        "to trusted origins."
                    )
            else:
                advice = recommendations.get(
                    header.lower().strip(),
                    "Review this security header and configure it appropriately."
                )
                lines.append("- " + advice)

    if data.get("csp_report_only"):
        lines.extend([
            "",
            "CSP REPORT-ONLY POLICY DETECTED",
            "Monitoring only - not an enforced policy.",
            "Review and enforce a suitable CSP when ready."
        ])

    lines.extend([
        "",
        "IMPORTANT NOTES",
        "This score evaluates security header configuration only.",
        "It does not prove an exploitable vulnerability.",
        "Review findings manually before making security decisions.",
        "",
        "Generated by YAZAN AI BUG HUNTER"
    ])

    wrapped = []
    for line in lines:
        safe = line.encode("ascii", "replace").decode("ascii")
        wrapped.extend(textwrap.wrap(safe, 78) or [""])

    # 42 content lines per page, leaving room for the page number.
    page_chunks = [
        wrapped[index:index + 42]
        for index in range(0, len(wrapped), 42)
    ] or [[]]

    page_count = len(page_chunks)

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        None,  # Pages object is filled after page IDs are known.
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    ]

    page_ids = []

    for page_index, chunk in enumerate(page_chunks):
        page_id = 4 + page_index * 2
        content_id = page_id + 1
        page_ids.append(page_id)

        commands = []
        y = 790

        for line_index, line in enumerate(chunk):
            size = 17 if page_index == 0 and line_index == 0 else 10
            escaped = (
                line.replace("\\", "\\\\")
                .replace("(", "\\(")
                .replace(")", "\\)")
            )

            commands.append(
                "BT /F1 " + str(size) + " Tf 45 " + str(y)
                + " Td (" + escaped + ") Tj ET"
            )
            y -= 17

        footer = "Page " + str(page_index + 1) + " of " + str(page_count)
        commands.append(
            "BT /F1 8 Tf 500 30 Td (" + footer + ") Tj ET"
        )

        stream = "\n".join(commands).encode("ascii")

        page_object = (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 3 0 R >> >> "
            b"/Contents " + str(content_id).encode() + b" 0 R >>"
        )

        content_object = (
            b"<< /Length " + str(len(stream)).encode()
            + b" >>\nstream\n" + stream + b"\nendstream"
        )

        objects.extend([page_object, content_object])

    kids = " ".join(str(page_id) + " 0 R" for page_id in page_ids)
    objects[1] = (
        "<< /Type /Pages /Kids [" + kids + "] /Count "
        + str(page_count) + " >>"
    ).encode("ascii")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]

    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(
            str(number).encode() + b" 0 obj\n"
            + obj + b"\nendobj\n"
        )

    xref = len(pdf)
    pdf.extend(
        ("xref\n0 " + str(len(objects) + 1)
         + "\n0000000000 65535 f \n").encode()
    )

    for offset in offsets[1:]:
        pdf.extend(("%010d 00000 n \n" % offset).encode())

    pdf.extend(
        b"trailer\n<< /Size " + str(len(objects) + 1).encode()
        + b" /Root 1 0 R >>\nstartxref\n"
        + str(xref).encode() + b"\n%%EOF"
    )

    return bytes(pdf)
