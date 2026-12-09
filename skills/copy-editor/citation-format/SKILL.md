---
name: citation-format
description: Formats a source as an APA or MLA citation. Use it for every entry of the reference list.
---

# Citation format

Give the script a JSON object on stdin and a style:

    echo '{"authors": ["Smith, J.", "Lee, K."], "year": 2023, "title": "Sleep and focus", "venue": "Journal of Sleep", "url": "https://example.org/x"}' | python3 scripts/cite.py --style apa

Styles: apa (default) and mla. Fields: authors (a list, "Last, F."), year, title, venue and url; leave out what you do not have, and the script leaves it out too.
