"""Score a source from the JSON object on stdin: type, year, has_data, independent."""

import datetime
import json
import sys

BASE = {"peer-reviewed": 50, "government": 40, "news": 30, "blog": 15, "social": 5}

source = json.load(sys.stdin)
kind = source.get("type", "")
if kind not in BASE:
    sys.exit(f"unknown type {kind!r}; use one of {', '.join(BASE)}")
score = BASE[kind]
reasons = [f"{kind}: {score}"]
if source.get("has_data"):
    score += 20
    reasons.append("shows its data: +20")
if source.get("independent"):
    score += 15
    reasons.append("independent of its subject: +15")
age = datetime.date.today().year - int(source.get("year") or 0)
if 0 <= age <= 3:
    score += 15
    reasons.append("recent: +15")
grade = "A" if score >= 80 else "B" if score >= 60 else "C" if score >= 40 else "D"
print(json.dumps({"score": score, "grade": grade, "reasons": reasons}))
