"""Look up articles in the local Kiwix Wikipedia dumps (ZIM) before searching the web.

Usage:
  uv run --locked --with libzim python scripts\\wiki.py <lang> <title or words> [--full] [--search] [--dump PATH]

Prints the dump file, article path and plain text so the locator can be written into the evidence record.
"""

from __future__ import annotations

import argparse
import html
import os
import re
from pathlib import Path

from libzim.reader import Archive
from libzim.search import Query, Searcher
from libzim.suggestion import SuggestionSearcher

DUMPS = Path(os.environ.get("KIWIX_DIR", "kiwix"))  # folder of the ZIM dumps; set KIWIX_DIR to use another
# Full-text dumps first; "top" keeps only popular articles and "mini" only lead sections.
PREFERENCE = ("_all_nopic_", "_all_maxi_", "_top1m_nopic_", "_top_nopic_", "_all_mini_")


def dumps(lang: str) -> list[Path]:
    files = sorted(DUMPS.glob(f"wikipedia_{lang}_*.zim"), key=lambda p: p.name, reverse=True)
    ordered = [path for kind in PREFERENCE for path in files if kind in path.name]
    if not ordered:
        raise SystemExit(f"no Wikipedia dump for '{lang}' in {DUMPS}")
    return ordered


def find(archive: Archive, query: str, search: bool) -> list[str]:
    if search:
        return [hit.path for hit in Searcher(archive).search(Query().set_query(query)).get_results(0, 10)]
    return list(SuggestionSearcher(archive).suggest(query).get_results(0, 10))


def plain(raw: bytes) -> str:
    text = raw.decode("utf-8", "replace")
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?i)<(br|/p|/h\d|/li|/tr)\b[^>]*>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    lines = (re.sub(r"[ \t\u00a0]+", " ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", help="ko, en, ja ...")
    parser.add_argument("query")
    parser.add_argument("--dump", type=Path, help="a specific .zim file")
    parser.add_argument("--search", action="store_true", help="full-text search instead of title lookup")
    parser.add_argument("--full", action="store_true", help="print the whole article, not the first 3000 chars")
    args = parser.parse_args()

    for dump in [args.dump] if args.dump else dumps(args.lang):
        archive = Archive(dump)
        found = find(archive, args.query, args.search)
        if found:
            break
        print(f"not in {dump.name}")
    else:
        raise SystemExit("not found in the local dumps; check other forms or use external sources")
    print(f"dump: {dump.name}")
    print("candidates:", " | ".join(found))
    entry = archive.get_entry_by_path(found[0])
    item = entry.get_redirect_entry().get_item() if entry.is_redirect else entry.get_item()
    text = plain(bytes(item.content))
    print(f"article: {entry.title} (path {item.path})\n")
    print(text if args.full else text[:3000])


if __name__ == "__main__":
    main()
