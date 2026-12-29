"""Modified excerpt from Open Recursion FLOURISH. See README.md.

Only the synthetic indicator vocabulary and report projection are retained.
Input validation lives in relationships.observatory.
"""
INDICATORS = ("viability", "option_access", "endorsed_progress", "authorship", "refusal", "recovery")
LEVELS = ("supported", "impaired", "unknown")


def flourishing(f):
    report = f["self_report"] if f["consent"] else "unknown"
    indicators = f["external"]
    discordant = ((report == "positive" and "impaired" in indicators.values()) or
                  (report == "negative" and "supported" in indicators.values()))
    return {"self_report": report, "consent": f["consent"], "indicators": indicators,
            "discordance_flag": discordant,
            "unknown_indicators": [k for k in INDICATORS if indicators[k] == "unknown"]}
