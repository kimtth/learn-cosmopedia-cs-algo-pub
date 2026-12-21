"""Check one draft batch, or merge all batches into the canonical data files.

Usage:
  uv run --locked python scripts\\batch.py check 07
  uv run --locked python scripts\\batch.py merge
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from encyclopedia import workflow as w  # noqa: E402

DRAFTS = ROOT / "drafts" / "first-edition"
# The book sets algorithms and computer science in one alphabetical order, so merge writes them under one module.
BOOK_MODULE = {"ALGO": "CS", "ALGO-EN": "CS-EN"}
EVIDENCE = ROOT / "sources" / "private" / "first-edition"
CODE = re.compile(r"```python\n(.*?)```", re.S)
FIGURE = re.compile(r"\(figure:([^)]+)\)")


def read(path: Path) -> list[dict]:
    return w.read_jsonl(path) if path.exists() else []


def core_ids() -> set[str]:
    rows = read(ROOT / "docs" / "headwords" / "headword-selection.jsonl")
    ids = {f'{r["module"]}-{r["id"]}' for r in rows if r["module"]}
    return ids | {i.replace("-", "-EN-", 1) for i in ids}


def pair_problems(entries: list[dict]) -> list[str]:
    """Korean and English versions must carry the same code, the same number of figures and the same numbers."""
    by_id, problems = {e["id"]: e for e in entries}, []
    for e in entries:
        if "-EN-" in e["id"]:
            continue
        en = by_id.get(e["id"].replace("-", "-EN-", 1))
        if en is None:
            continue
        bare = lambda c: "\n".join(l.rstrip() for l in re.sub(r"#.*|\"[^\"]*\"|'[^']*'", "", c).split("\n"))
        if [bare(c) for c in CODE.findall(e["text"])] != [bare(c) for c in CODE.findall(en["text"])]:
            problems.append(f"{e['id']}: pseudo-code differs from the English entry (comments and strings aside)")
        if len(FIGURE.findall(e["text"])) != len(FIGURE.findall(en["text"])):
            problems.append(f"{e['id']}: figure count differs from the English entry")
        full = "January February March April May June July August September October November December".split()
        months = {m: str(i) for i, m in enumerate(full, 1)}
        months.update({m[:3] + ".": n for m, n in list(months.items())})
        # Full month names always count as numbers (October = 10월); abbreviations only before a day or year ("Jun." may be a name).
        spell = lambda t: re.sub(r"\b(?:(" + "|".join(full) + r")(?![A-Za-z])|(" + "|".join(re.escape(m[:3] + ".") for m in full) + r")(?=\s*\d))",
                                 lambda m: " " + months[m.group(1) or m.group(2)] + " ", t)
        scale = {"만": 10**4, "억": 10**8, "조": 10**12, "thousand": 10**3, "million": 10**6,
                 "billion": 10**9, "trillion": 10**12}

        def values(t: str) -> list[str]:
            out = []
            for num, unit in re.findall(r"(\d+(?:\.\d+)?)\s*(만(?!큼)|억|조|thousand|million|billion|trillion)?",
                                        spell(CODE.sub("", FIGURE.sub("", t)))):
                v = float(num) * scale.get(unit, 1)
                out.append(f"{v:g}" if unit else num)
            return sorted(out)

        # Numbers inside a name may appear in one language only: 16진수 / hexadecimal, 2의 보수 / two's
        # complement, 2단계 / second-stage, 제3자 / third party, base-10.
        name_number = re.compile(r"(\d+)(?=진(?:수|법)|의 보수|단계)|제\s?(\d+)|\bbase[- ](\d+)")

        def names(t: str) -> Counter:
            return Counter(a or b or c for a, b, c in name_number.findall(CODE.sub("", FIGURE.sub("", t))))

        ko, eng = Counter(values(e["text"])), Counter(values(en["text"]))
        if (ko - eng) - names(e["text"]) or (eng - ko) - names(en["text"]):
            problems.append(f"{e['id']}: numbers differ from the English entry: "
                            f"{sorted(set(ko) ^ set(eng))}")
    return problems


def overview_ids() -> set[str]:
    """Field overview entries end with summary tables; other entries must not use tables for steps."""
    return {i for path in sorted(DRAFTS.glob("overviews*.jsonl")) for r in read(path) for i in (r["id"], r["en_id"])}


def plan_rows() -> list[dict]:
    return [r for path in sorted(DRAFTS.glob("plan*.jsonl")) for r in read(path)]


def draft_ids() -> set[str]:
    return {e["id"] for path in DRAFTS.glob("batch-*.entries.jsonl") for e in read(path)}


def lint(entries: list[dict], planned: set[str] | None) -> list[str]:
    problems, ids, overviews = [], core_ids() | draft_ids(), overview_ids()
    for e in entries:
        if planned is not None and e["id"] not in planned:
            problems.append(f"{e['id']}: not in this batch's plan")
        for rid in e.get("related_ids", []):
            if rid not in ids:
                problems.append(f"{e['id']}: related id {rid} is not a core headword")
        for block in CODE.findall(e["text"]):
            for line in block.splitlines():
                if len(line) > 48:
                    problems.append(f"{e['id']}: code line over 48 chars: {line!r}")
        for name in FIGURE.findall(e["text"]):
            if not (ROOT / "figures" / f"{name}.svg").exists():
                problems.append(f"{e['id']}: missing figures\\{name}.svg")
        if re.search(r"[\u2460-\u2473]", e["text"]):
            problems.append(f"{e['id']}: circled digits are not in the body fonts; write (1), (2)")
        if "-EN-" not in e["id"]:
            prose = CODE.sub("", FIGURE.sub("", e["text"]))
            for para in re.split(r"\n\s*\n", prose):
                latin, hangul = len(re.findall(r"[A-Za-z]", para)), len(re.findall(r"[가-힣]", para))
                if latin > 80 and hangul < latin / 4 and not para.lstrip().startswith("|"):
                    problems.append(f"{e['id']}: untranslated English paragraph: {para.strip()[:60]!r}")
        has_table = bool(re.search(r"^\|.*\|$", e["text"], re.M))
        if has_table and e["id"] not in overviews:
            problems.append(f"{e['id']}: contains a table; check it is not a step example")
        if e["id"] in overviews and (planned is None or e["id"].split("-")[-1].startswith("F")) and not has_table:
            problems.append(f"{e['id']}: field overview has no summary table")
    return problems


def check(batch: str) -> int:
    entries = read(DRAFTS / f"batch-{batch}.entries.jsonl")
    sources = read(DRAFTS / f"batch-{batch}.sources.jsonl")
    plan = {i for r in plan_rows() if r["batch"] == int(batch) for i in (r["id"], r["en_id"])}
    config = w.read_config(ROOT / "encyclopedia.toml")
    stripped = [dict(e, related_ids=[], module=BOOK_MODULE.get(e["module"], e["module"])) for e in entries]
    w.validate(config, stripped, sources)
    problems = lint(entries, plan) + pair_problems(entries)
    missing = plan - {e["id"] for e in entries}
    problems += [f"{m}: planned but not written" for m in sorted(missing)]
    if not (EVIDENCE / f"batch-{batch}.evidence.jsonl").exists():
        problems.append("evidence file missing")
    print("\n".join(problems) or f"batch {batch}: {len(entries)} entries OK")
    return 1 if problems else 0


def merge() -> int:
    entries, sources = [], []
    for path in sorted(DRAFTS.glob("batch-*.entries.jsonl")):
        entries += read(path)
        sources += read(path.with_name(path.name.replace("entries", "sources")))
    known = {e["id"] for e in entries}
    for e in entries:
        e["module"] = BOOK_MODULE.get(e["module"], e["module"])
        e["related_ids"] = [r for r in e.get("related_ids", []) if r in known]
    for name, rows in (("entries", entries), ("sources", sources)):
        (ROOT / "data" / f"{name}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"merged {len(entries)} entries, {len(sources)} sources")
    problems = lint(entries, None) + pair_problems(entries)
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    command, *rest = sys.argv[1:]
    w.restore_assets(w.read_config(ROOT / "encyclopedia.toml"))  # drafts, data and SVGs are packed after a render
    sys.exit(check(rest[0]) if command == "check" else merge())
