# Research Desk

A research and writing desk: an editor runs researchers, analysts and writers, and the research team goes a fourth layer deeper to find and rank sources.

A sample family for Protean: 12 agents in 4 layers, and every agent that has sub-agents has at least two. It uses MCP servers, skills and hooks, so it can be used to try out each of them.

## The agents

```text
Editor in Chief (editor)
├── Research Lead (researcher)
│   ├── Web Scout (web-scout)
│   │   ├── Query Writer (query-writer)
│   │   └── Source Ranker (source-ranker)
│   └── Paper Reader (paper-reader)
├── Analysis Lead (analyst)
│   ├── Data Cruncher (data-cruncher)
│   └── Fact Checker (fact-checker)
└── Writing Lead (writer)
    ├── Drafter (drafter)
    └── Copy Editor (copy-editor)
```

## MCP servers

| Agent | Server | Kind | What it does |
| --- | --- | --- | --- |
| Web Scout | `deepwiki` | external | DeepWiki's public MCP server: questions about public code repositories. No key needed. |
| Paper Reader | `notes` | started by Protean, stdio | A notebook that keeps notes between calls (Python, stdio). It writes its file next to the server, so the folder has a .gitignore. |
| Data Cruncher | `calc` | started by Protean, http | Statistics tools: describe, percent_change, correlation, percentile (Node, streamable HTTP). |

## Skills

| Agent | Skill | What it does |
| --- | --- | --- |
| Editor in Chief | `editorial-style` | The desk's voice and structure rules (text only). |
| Web Scout | `search-operators` | Search operators that narrow results (text only). |
| Source Ranker | `source-grading` | Scores a source from its type, age, data and independence (Python). |
| Data Cruncher | `stats-sanity` | Checks to run before a figure is reported (text only). |
| Drafter | `outline-template` | The outline to fill in before writing (text only). |
| Copy Editor | `citation-format` | Formats a source as an APA or MLA citation (Python). |

## Hooks

| Hook | Agent | Event | Command | What it does |
| --- | --- | --- | --- | --- |
| `turn-log` | Editor in Chief | turnStart | `python3 log.py start` (in `hooks/editor/research-log/`) | Logs each question the desk is given (Python). |
| `text-start-note` | Editor in Chief | textStart | `echo "text started" >> "${TMPDIR:-/tmp}/research-desk-text.log"` | No folder: a line in a log file whenever an agent starts writing text (shell one-liner). |
| `text-log` | Editor in Chief | textEnd | `python3 log.py text` (in `hooks/editor/research-log/`) | Logs how many words each piece of text had; shares the folder `research-log` with turn-log. |
| `media-start-note` | Drafter | mediaStart | `cat >> "${TMPDIR:-/tmp}/research-desk-media.log"` | No folder: appends the event itself to a log when a picture or sound starts (shell one-liner). |
| `media-archive` | Drafter | mediaEnd | `python3 archive.py` (in `hooks/drafter/media-archive/`) | Copies each finished media file into an archive folder (Python). |

## What you need installed

- python3: Python 3.10 or newer
- node: Node 18 or newer

Nothing is installed for you: the servers and scripts use only the standard library of these tools.

## Values to set

Protean asks for a value for every name the family lists before it can be saved. They stay on your computer and are never published.

| Name | Where | What to put |
| --- | --- | --- |
| `NOTES_FILE` | MCP server `notes` (Paper Reader) | The file the notes are kept in, for example `notes.json`. |

## Try it

- Is a four-day work week better for productivity? Write 500 words with sources.
- What do we know about how much sleep teenagers need? Keep it under 400 words.

## Files the hooks and servers write

Some scripts write logs or notes next to themselves. Those folders have a `.gitignore`, so they are not published.
