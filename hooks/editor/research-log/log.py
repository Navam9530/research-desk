"""Appends one line per event to log.jsonl: what the desk was asked and how much it wrote.

Run as `python3 log.py start` for turnStart and `python3 log.py text` for textEnd.
"""

import json
import sys
import time

kind = sys.argv[1] if len(sys.argv) > 1 else "event"
event = json.load(sys.stdin)
row = {
    "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "kind": kind,
    "agent": event.get("agentId"),
    "turn": event.get("turnId"),
}
if kind == "start":
    row["question"] = str((event.get("input") or {}).get("text", ""))[:200]
elif kind == "text":
    row |= {
        "words": len(str(event.get("text", "")).split()),
        "thinking": event.get("thinking"),
        "completed": event.get("completed"),
    }
with open("log.jsonl", "a", encoding="utf-8") as out:
    out.write(json.dumps(row) + "\n")
