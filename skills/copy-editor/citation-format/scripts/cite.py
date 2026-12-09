"""Format the source in the JSON object on stdin as an APA or MLA citation."""

import argparse
import json
import sys


def names(authors: list[str], style: str) -> str:
    if not authors:
        return ""
    if len(authors) == 1:
        return authors[0]
    if style == "mla":
        return (
            f"{authors[0]}, et al."
            if len(authors) > 2
            else f"{authors[0]}, and {authors[1]}"
        )
    return ", ".join(authors[:-1]) + f", & {authors[-1]}"


def end(text: str) -> str:
    """The text with a full stop, unless it already ends with punctuation."""
    return text if not text or text.endswith((".", "?", "!")) else text + "."


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--style", choices=["apa", "mla"], default="apa")
    style = parser.parse_args().style
    source = json.load(sys.stdin)
    who = names(source.get("authors") or [], style)
    title, venue, url = (
        source.get("title", ""),
        source.get("venue", ""),
        source.get("url", ""),
    )
    year = source.get("year")
    if style == "apa":
        parts = [
            f"{who} ({year})." if who else f"({year}).",
            end(title),
            f"*{venue}*." if venue else "",
            url,
        ]
    else:
        parts = [
            end(who),
            f'"{end(title)}"' if title else "",
            f"*{venue}*," if venue else "",
            f"{year}," if year else "",
            url,
        ]
    print(" ".join(part for part in parts if part).strip().rstrip(","))


main()
