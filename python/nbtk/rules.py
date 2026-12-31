"""Engine-independent audit rules."""
LIMITS = {"file_bytes": 100 * 1024 * 1024}
def finding(severity, code, subject, message):
    return dict(severity=severity, code=code, subject=subject, message=message)
def summarize(findings):
    totals = {}
    for item in findings:
        key = item["severity"]
        totals[key] = totals.get(key, 0) + 1
    return totals
