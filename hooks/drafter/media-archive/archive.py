"""Copies the file of a finished media item into ./archive, so the chat's pictures and audio can be found later."""

import json
import shutil
import sys
from pathlib import Path

event = json.load(sys.stdin)
source = Path(event.get("path") or "")
if not source.is_file():
    print(f"nothing to archive: {source}", file=sys.stderr)
    sys.exit(0)
target = (
    Path("archive")
    / f"{event.get('chatId', 'chat')}-{event.get('id', 'media')}{source.suffix}"
)
target.parent.mkdir(exist_ok=True)
shutil.copy2(source, target)
print(
    f"archived {source.name} ({event.get('mimeType', 'unknown type')}, {event.get('sizeBytes', '?')} bytes) as {target}"
)
