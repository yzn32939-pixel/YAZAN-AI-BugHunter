WEIGHTS = {
    "Content-Security-Policy": 3,
    "Strict-Transport-Security": 2,
    "X-Frame-Options": 2,
    "X-Content-Type-Options": 1,
    "Referrer-Policy": 1,
    "Permissions-Policy": 1
}


def calculate_risk(findings):
    points = 0

    for item in findings:
        weight = WEIGHTS.get(item.get("header"), 0)
        status = item.get("status")
        quality = item.get("quality", "Review")

        if status == "Missing":
            points += weight
        elif status == "Present" and quality == "Weak":
            points += (weight + 1) // 2

    if points >= 6:
        return "HIGH", points
    elif points >= 3:
        return "MEDIUM", points

    return "LOW", points
