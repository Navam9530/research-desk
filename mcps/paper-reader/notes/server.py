"""Notes: an MCP server (stdio) that keeps a notebook for the agent between calls.

The notes live in the file NOTES_FILE names (default: notes.json in the server's folder).
Standard library only.
"""

import json
import os
import sys
from pathlib import Path

NAME = "notes"
VERSION = "0.1.0"


def tool(
    name: str,
    description: str,
    properties: dict | None = None,
    required: list[str] | None = None,
) -> dict:
    schema = {
        "type": "object",
        "properties": properties or {},
        "required": required or [],
    }
    return {"name": name, "description": description, "inputSchema": schema}


FILE = Path(os.environ.get("NOTES_FILE") or "notes.json")


def load() -> dict[str, str]:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}


def save(notes: dict[str, str]) -> None:
    FILE.write_text(json.dumps(notes, indent=2), encoding="utf-8")


def add_note(args: dict) -> str:
    notes = load()
    title = args["title"].strip()
    notes[title] = args["text"]
    save(notes)
    return f"saved '{title}' ({len(notes)} notes)"


def list_notes(args: dict) -> str:
    rows = [
        f"{title} ({len(text.split())} words)" for title, text in sorted(load().items())
    ]
    return "\n".join(rows) or "no notes yet"


def read_note(args: dict) -> str:
    notes = load()
    if args["title"] not in notes:
        raise ValueError(f"no note titled '{args['title']}'")
    return notes[args["title"]]


def delete_note(args: dict) -> str:
    notes = load()
    if notes.pop(args["title"], None) is None:
        raise ValueError(f"no note titled '{args['title']}'")
    save(notes)
    return f"deleted '{args['title']}'"


TITLE = {"title": {"type": "string"}}
TOOLS = [
    tool(
        "add_note",
        "Save a note under a title, replacing an older one with the same title.",
        {**TITLE, "text": {"type": "string"}},
        ["title", "text"],
    ),
    tool("list_notes", "List the titles of all notes with their length."),
    tool("read_note", "Read a note by its title.", TITLE, ["title"]),
    tool("delete_note", "Delete a note by its title.", TITLE, ["title"]),
]
FUNCTIONS = {
    "add_note": add_note,
    "list_notes": list_notes,
    "read_note": read_note,
    "delete_note": delete_note,
}

# ---- the protocol: the same in every sample server -----------------------------------------------

SUPPORTED = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


def error(msg_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def respond(message: dict) -> dict | None:
    """The JSON-RPC response to one message, or None when it is a notification."""
    msg_id = message.get("id")
    if msg_id is None:  # notifications/initialized, notifications/cancelled, ...
        return None
    method = message.get("method")
    params = message.get("params") or {}
    if method == "initialize":
        asked = params.get("protocolVersion")
        result = {
            "protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": NAME, "version": VERSION},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        run = FUNCTIONS.get(params.get("name"))
        if run is None:
            return error(msg_id, -32602, f"Unknown tool: {params.get('name')}")
        try:
            text, failed = run(params.get("arguments") or {}), False
        # A tool that fails is a result the model can read, not a crash.
        except Exception as exc:  # noqa: BLE001
            text, failed = f"{type(exc).__name__}: {exc}", True
        result = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        return error(msg_id, -32601, f"Method not found: {method}")
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


# ---- the transport: one JSON message per line on stdin and stdout --------------------------------


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            reply = error(None, -32700, "Parse error")
        else:
            if isinstance(message, dict):
                reply = respond(message)
            else:
                reply = error(None, -32600, "Invalid Request")
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


main()
