"""Local, review-gated builds for an independent encyclopedia."""
from __future__ import annotations

import argparse
import csv
from datetime import date
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import tomllib
from typing import Any

import pymupdf
from fontTools.ttLib import TTFont

from encyclopedia import assets, copy_gate, layout

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"en", "ko", "ja"}
XREF_MODULE = "-xref"
XREF_HEADING = {"en": "Cross-references", "ko": "상호 참조", "ja": "相互参照"}
INDEX_MODULE = "-index"
INDEX_HEADING = {"en": "Index", "ko": "색인", "ja": "索引"}
BODY_HEADING = {"en": "Main text", "ko": "본문", "ja": "本文"}
COVER_HEADING = {"en": "Cover", "ko": "표지", "ja": "表紙"}
BACK_HEADING = {"en": "Back cover", "ko": "뒷표지", "ja": "裏表紙"}
COVER_COLOR = (0.09, 0.10, 0.105)
BACK_FONTS = ("Gelasio-Bold.ttf", "Gelasio-Regular.ttf")
REVIEW_CHECKS = [
    "scope_and_headwords", "sentence_evidence_and_identity",
    "terminology_and_translations", "formulas_tables_and_figures",
    "copy_and_source_rights", "pdf_visual_and_text_review",
]


class WorkflowError(ValueError):
    """An actionable input or publication failure."""


STARTED = time.monotonic()


def log(message: str) -> None:
    """A progress line with the time since the command started, so a long render shows where it is."""
    elapsed = int(time.monotonic() - STARTED)
    print(f"[{elapsed // 60:02d}:{elapsed % 60:02d}] {message}", flush=True)


def _process_alive(pid: int) -> bool:
    if os.name == "nt":
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


class render_lock:
    """Only one render at a time: two renders share the section cache and the release files."""

    def __enter__(self):
        out = ROOT / "out"
        out.mkdir(exist_ok=True)
        self.path = out / "render.lock"
        for _ in range(2):
            try:
                with self.path.open("x", encoding="utf-8") as stream:
                    stream.write(str(os.getpid()))
                return self
            except FileExistsError:
                text = self.path.read_text(encoding="utf-8").strip()
                require(not (text.isdigit() and _process_alive(int(text))),
                        f"Another render is running (process {text}); wait for it to finish")
                self.path.unlink()  # left by a render that was stopped
        raise WorkflowError(f"Cannot take the render lock: {self.path}")

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)
        return False


def require(condition: object, message: str) -> None:
    if not condition:
        raise WorkflowError(message)


def nonempty(value: object, label: str) -> str:
    require(isinstance(value, str) and bool(value.strip()), f"{label}: expected nonempty text")
    if not isinstance(value, str):
        raise WorkflowError(f"{label}: expected text")
    return value


def local_path(value: str | Path) -> Path:
    path = (ROOT / value).resolve()
    require(path.is_relative_to(ROOT), f"Path must stay inside this project: {value}")
    return path


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise WorkflowError(f"{path.name}:{number}: {error.msg}") from error
            require(isinstance(row, dict), f"{path.name}:{number}: expected a JSON object")
            rows.append(row)
    return rows


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as stream:
        config = tomllib.load(stream)
    book = config.get("book", {})
    require(isinstance(book, dict), "book: expected a table")
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]*", nonempty(book.get("slug"), "book.slug")),
            "book.slug: use lowercase letters, digits and hyphens")
    for key in ("title", "footer"):
        nonempty(book.get(key), f"book.{key}")
    require(book.get("language") in LANGUAGES, "book.language: use en, ko or ja")
    modules = config.get("modules")
    require(isinstance(modules, list) and modules, "Define at least one [[modules]] table")
    ids = set()
    for module in modules:
        require(isinstance(module, dict), "modules: expected tables")
        key = nonempty(module.get("id"), "module.id")
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", key) and key not in ids,
                f"Invalid or duplicate module id: {key}")
        ids.add(key)
        nonempty(module.get("label"), f"{key}.label")
        require(module.get("language") in LANGUAGES, f"{key}.language: use en, ko or ja")
    paths = config.get("paths")
    require(isinstance(paths, dict), "Define [paths]")
    for key in ("entries", "sources", "fonts", "figures", "review"):
        local_path(nonempty(paths.get(key), f"paths.{key}"))
    return config


def string_list(value: object, label: str) -> list[str]:
    require(isinstance(value, list), f"{label}: expected a list")
    if not isinstance(value, list):
        raise WorkflowError(f"{label}: expected a list")
    for item in value:
        nonempty(item, label)
    require(len(value) == len(set(value)), f"{label}: duplicate values")
    return value


def validate(
    config: dict[str, Any], records: list[dict[str, Any]], sources: list[dict[str, Any]],
    *, publication: bool = False, comparisons: list[dict[str, Any]] | None = None,
) -> None:
    require(records, "No entries. Add draft entries first, or use --sample.")
    modules = {module["id"]: module for module in config["modules"]}
    source_map = {}
    for source in sources:
        key = nonempty(source.get("id"), "source.id")
        require(key not in source_map, f"Duplicate source id: {key}")
        source_map[key] = source
        for field in ("title", "publisher", "checked_at", "locator", "license"):
            nonempty(source.get(field), f"{key}.{field}")
        date.fromisoformat(source["checked_at"])
        require(source.get("kind") in {"dump", "enterprise", "external", "original"},
                f"{key}.kind: use dump, enterprise, external or original")
        if source["kind"] in {"external", "enterprise"}:
            require(re.match(r"^https?://\S+$", source["locator"]), f"{key}: record a source URL")
        if source["kind"] == "dump":
            nonempty(source.get("snapshot"), f"{key}.snapshot")
            nonempty(source.get("article"), f"{key}.article")
    ids, heads = set(), set()
    for record in records:
        key = nonempty(record.get("id"), "entry.id")
        require(key not in ids, f"Duplicate entry id: {key}")
        ids.add(key)
        module = record.get("module")
        require(module in modules, f"{key}: unknown module {module}")
        head = nonempty(record.get("headword"), f"{key}.headword")
        head_key = (module, layout.fold(layout.display_headword(head)))
        require(head_key not in heads, f"{key}: duplicate headword; review identity or add a qualifier")
        heads.add(head_key)
        body = nonempty(record.get("text"), f"{key}.text")
        for match in layout.CODE_FENCE.finditer(body):
            require(match.group(1) in ("", "python"), f"{key}: code blocks use ```python")
            long_lines = [line for line in match.group(2).expandtabs(4).split("\n") if len(line) > layout.CODE_MAX_COLS]
            require(not long_lines, f"{key}: code lines must fit {layout.CODE_MAX_COLS} characters: {long_lines[0] if long_lines else ''}")
        require("`" not in layout.CODE_FENCE.sub("", body),
                f"{key}: inline backticks are unsupported; use a fenced ```python block for code")
        for match in layout.MATH_SPAN.finditer(body):
            expression = match.group(1) if match.group(1) is not None else match.group(2)
            nonempty(expression, f"{key}.math")
            require(not re.search(r"\\[A-Za-z]+", layout.math_text(expression)),
                    f"{key}: unsupported LaTeX command; simplify or supply an outlined SVG")
        for name in re.findall(r"figure:([^)\s]+)", body):
            require(re.fullmatch(r"[\w-]+", name), f"{key}: invalid figure name")
            require((local_path(config["paths"]["figures"]) / f"{name}.svg").is_file(),
                    f"{key}: missing figure {name}.svg")
        for field in ("aliases", "related_ids", "source_ids"):
            string_list(record.get(field), f"{key}.{field}")
        require(record["source_ids"], f"{key}: at least one source is required")
        require(set(record["source_ids"]) <= source_map.keys(), f"{key}: unknown source id")
        require(record.get("review_status") in {"draft", "approved"}, f"{key}: invalid review_status")
        for field in ("foreign", "reading", "lifespan_label", "sort_key"):
            require(field not in record or isinstance(record[field], str), f"{key}.{field}: expected text")
        for field in ("preserve_paragraphs", "sample"):
            require(field not in record or type(record[field]) is bool, f"{key}.{field}: expected boolean")
        if publication:
            require(record.get("sample") is not True, f"{key}: layout samples cannot be published")
            require(record["review_status"] == "approved", f"{key}: entry is not approved")
            for source_id in record["source_ids"]:
                require(source_map[source_id].get("rights_verified") is True,
                        f"{key}: source rights are not verified: {source_id}")
    for record in records:
        require(set(record["related_ids"]) <= ids, f"{record['id']}: dangling related_ids")
        require(record["id"] not in record["related_ids"], f"{record['id']}: self reference")
    if publication:
        nonempty(config["book"].get("text_license"), "book.text_license (publication)")
        check_comparisons(config, records, source_map, comparisons or [])


def check_comparisons(
    config: dict[str, Any], records: list[dict[str, Any]], sources: dict[str, dict[str, Any]],
    comparisons: list[dict[str, Any]],
) -> None:
    modules = {module["id"]: module for module in config["modules"]}
    pairs = {}
    for row in comparisons:
        for field in ("entry_id", "source_id", "language", "text"):
            nonempty(row.get(field), f"comparison.{field}")
        key = (row["entry_id"], row["source_id"], row["language"])
        require(key not in pairs, f"Duplicate comparison: {key}")
        pairs[key] = row["text"]
    for record in records:
        language = modules[record["module"]]["language"]
        for source_id in record["source_ids"]:
            if sources[source_id]["kind"] == "original":
                continue
            key = (record["id"], source_id, language)
            require(key in pairs, f"Missing same-language comparison text: {key}")
            result = copy_gate.check(record["text"], [pairs[key]], language in {"ko", "ja"})
            require(not result["fail"],
                    f"Copy gate failed: {record['id']} / {source_id}; share={result['share']}, run={result['run']}")


def configure_layout(config: dict[str, Any]) -> None:
    layout.BOOK_TITLE = config["book"]["footer"]
    layout.MODULE_LABEL = {module["id"]: module["label"] for module in config["modules"]}
    layout.MODULE_LANG = {module["id"]: module["language"] for module in config["modules"]}
    layout.FONT_DIR = str(local_path(config["paths"]["fonts"]))
    layout.NOTO_DIR = layout.FONT_DIR
    layout.FIGURES = str(local_path(config["paths"]["figures"]))
    layout.FIGURE_SLOTS.clear()
    for function in (layout._coverage_font, layout._font_for_character, layout._measure_font, layout._text_width):
        function.cache_clear()


def doctor(config: dict[str, Any]) -> dict[str, str]:
    directory = local_path(config["paths"]["fonts"])
    names = set(layout.FALLBACK_FONTS) | set(layout.CODE_FONTS) | set(BACK_FONTS) | {name for family in layout.FONTS.values() for name in family}
    fingerprints = {}
    for name in sorted(names):
        path = directory / name
        require(path.is_file(), f"Missing bundled font: {name}")
        with TTFont(path, lazy=True) as font:
            license_text = font["name"].getDebugName(13) or ""
            require("Open Font License" in license_text, f"Font lacks OFL license metadata: {name}")
        fingerprints[str(path.relative_to(ROOT))] = sha256(path)
    for name in ("Liberation", "Gelasio", "NotoSerifCJK", "NotoSansCJK", "NotoSans", "NotoSansMath", "NotoSansSymbols2", "NotoSansMono"):
        path = directory / f"{name}-LICENSE.txt"
        require(path.is_file(), f"Missing font license: {name}")
        fingerprints[str(path.relative_to(ROOT))] = sha256(path)
    return fingerprints


def fingerprint(config: dict[str, Any], inputs: list[Path]) -> dict[str, str]:
    files = set(inputs)
    files.add(ROOT / "encyclopedia" / "cosmopedia.png")
    files.update((ROOT / "encyclopedia").glob("*.py"))
    files.update((ROOT / "scripts").glob("*.py"))
    files.update((ROOT / "scripts").glob("*.ps1"))
    for pattern in ("*.ttf", "*-LICENSE.txt"):
        files.update(local_path(config["paths"]["fonts"]).glob(pattern))
    files.update(local_path(config["paths"]["figures"]).glob("*.svg"))
    files.update(ROOT / name for name in ("pyproject.toml", "uv.lock", "LICENSE"))
    return {str(path.relative_to(ROOT)): sha256(path) for path in sorted(files) if path.is_file()}


def check_review(review: dict[str, Any], expected: dict[str, str]) -> None:
    require(review.get("schema_version") == 1, "Unsupported publication review schema")
    require(review.get("inputs") == expected, "Review is stale: inputs, layout, dependencies or assets changed")
    require(review.get("ready_for_publication") is True, "Publication is not approved")
    require(review.get("pending_checks") == [], "Publication review has pending checks")
    nonempty(review.get("reviewer"), "review.reviewer")
    date.fromisoformat(nonempty(review.get("reviewed_at"), "review.reviewed_at"))
    checks = review.get("checks")
    require(isinstance(checks, dict) and set(checks) == set(REVIEW_CHECKS) and
            all(value is True for value in checks.values()), "Complete every publication review check")


def draw_hypercube(page: pymupdf.Page) -> None:
    # Project each bit onto a different axis; edges flip just one bit.
    axes = [63 * complex(math.cos(i * math.pi / 7), math.sin(i * math.pi / 7))
            for i in range(7)]
    points = []
    for vertex in range(128):
        offset = sum(axis * (((vertex >> i) & 1) - 0.5) for i, axis in enumerate(axes))
        points.append((layout.PAGE_W / 2 + offset.real, 486 + offset.imag))
    shape = page.new_shape()
    for i in range(7):
        for vertex, point in enumerate(points):
            neighbor = vertex ^ (1 << i)
            if vertex < neighbor:
                shape.draw_line(point, points[neighbor])
        shape.finish(color=(0.12, 0.49 + i * 0.07, 0.55 + i * 0.05),
                     width=0.85, closePath=False)
    for point in points:
        shape.draw_circle(point, 2.15)
    shape.finish(color=None, fill=(0.8, 1, 0.96))
    shape.commit()


def front_matter(config: dict[str, Any], path: Path, *, lang: str, publication: bool, build_date: str) -> None:
    state = "Publication" if publication else "DRAFT - NOT APPROVED FOR PUBLICATION"
    license_text = config["book"].get("text_license") or "Content license not selected. Do not distribute."
    title = edition_title(config, lang)
    lines = config["book"].get("cover_lines", [title])
    require(isinstance(lines, list) and 1 <= len(lines) <= 2 and
            all(isinstance(line, str) and line.strip() for line in lines), "Invalid cover_lines")
    typography = "en" if "".join(lines).isascii() else lang
    font_path = layout.font_path(layout.FONTS[typography][1])
    schoolbook = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "SCHLBKB.TTF"
    if not publication and typography == "en" and schoolbook.is_file():
        font_path = str(schoolbook)
    font = pymupdf.Font(fontfile=font_path)
    size = min(62, (layout.PAGE_W - 100) / max(font.text_length(s, fontsize=1) for s in lines))
    with pymupdf.open() as doc:
        page = doc.new_page(width=layout.PAGE_W, height=layout.PAGE_H)
        page.draw_rect(page.rect, color=None, fill=COVER_COLOR, overlay=False)
        for index, line in enumerate(lines):
            x = (layout.PAGE_W - font.text_length(line, fontsize=size)) / 2
            page.insert_text((x, 164 + index * 66), line, fontname="CoverTitle",
                             fontfile=font_path, fontsize=size, color=(0.96, 0.97, 0.96))
        draw_hypercube(page)
        page.insert_image(pymupdf.Rect(282, 758, 402, 838),
                          filename=str(ROOT / "encyclopedia" / "cosmopedia.png"))
        doc.set_metadata({"title": title, "subject": f"{state} / {build_date} / {license_text}"})
        # The assembled book needs the original cmap for text-layer repair.
        doc.save(path, garbage=4, deflate=True)


def back_matter(path: Path) -> None:
    """Publisher back cover matching the front's background and the supplied preview."""
    gold, gold_dark, shadow = (0.835, 0.690, 0.400), (0.478, 0.361, 0.157), (0.020, 0.039, 0.090)
    publisher, tagline = "K/A Press", "Knowledge, Architected."
    credit = "created by kimtth (https://github.com/kimtth)"
    with pymupdf.open() as doc:
        page = doc.new_page(width=layout.PAGE_W, height=layout.PAGE_H)
        page.draw_rect(page.rect, color=None, fill=COVER_COLOR)
        size, y = 40, layout.PAGE_H - 180
        x = (layout.PAGE_W - size) / 2
        layout.draw_publisher_logo(page, color="#050a17", size=size, x=x + 0.6, y=y + 0.9)
        layout.draw_publisher_logo(page, color="#d5b066", size=size, x=x, y=y)

        def spaced(text, baseline, name, size, spacing, color):
            font = pymupdf.Font(fontfile=layout.font_path(name))
            widths = [font.text_length(char, size) for char in text]
            x = (layout.PAGE_W - sum(widths) - spacing * (len(text) - 1)) / 2
            for char, width in zip(text, widths):
                page.insert_text((x, baseline), char, fontname=name, fontfile=layout.font_path(name),
                                 fontsize=size, color=color)
                x += width + spacing

        for dy, color in ((0.96, shadow), (0.42, gold_dark), (0, gold)):
            spaced(publisher, y + size + 26 + dy, BACK_FONTS[0], 15, 1.2, color)
        spaced(tagline, y + size + 44, BACK_FONTS[1], 8.5, 1.6, gold)
        font = pymupdf.Font(fontfile=layout.font_path(BACK_FONTS[1]))
        page.insert_text(((layout.PAGE_W - font.text_length(credit, 5)) / 2, layout.PAGE_H - 88), credit,
                         fontname=BACK_FONTS[1], fontfile=layout.font_path(BACK_FONTS[1]),
                         fontsize=5, color=COVER_COLOR)
        doc.set_metadata({"title": "Cosmopedia · back cover", "author": f"{publisher} — {tagline}"})
        doc.save(path, garbage=4, deflate=True)


def edition_title(config: dict[str, Any], lang: str) -> str:
    return (config["book"].get("titles") or {}).get(lang) or config["book"]["title"]


PREFLIGHT_CODE = re.compile(r"```python\n(.*?)```", re.S)
PREFLIGHT_MARKUP = set("*\\`_|")


def preflight(config: dict[str, Any], records: list[dict[str, Any]]) -> None:
    """Set every character each module uses on one probe page and run the render's own glyph check.

    A missing glyph or a broken text layer otherwise shows up only after a whole module has been typeset.
    """
    configure_layout(config)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    markers = out / "prelayout" / "preflight"
    markers.mkdir(parents=True, exist_ok=True)
    fonts = local_path(config["paths"]["fonts"])
    font_state = sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in fonts.glob("*.ttf"))
    used_markers = set()
    problems = []
    skipped = 0
    with tempfile.TemporaryDirectory(prefix="preflight-", dir=out) as temporary:
        for module in config["modules"]:
            rows = [row for row in records if row["module"] == module["id"]]
            if not rows:
                continue
            heads, prose, code = set(), [], set()
            for row in rows:
                heads.update(row["headword"])
                prose.append(row.get("foreign") or "")
                prose.extend(row.get("aliases", []))
                code.update("".join(PREFLIGHT_CODE.findall(row["text"])))
                prose.append(PREFLIGHT_CODE.sub("", re.sub(r"!\[[^\]]*\]\(figure:[^)]*\)|\\\(.*?\\\)", " ", row["text"], flags=re.S)))
            # Each character is set with its real neighbours, since a glyph's text mapping can depend on the font run around it.
            clean = lambda s: "".join(" " if c.isspace() or c in PREFLIGHT_MARKUP else c for c in s)
            windows = {}
            for text in prose:
                text = clean(text)
                for i, c in enumerate(text):
                    if c != " " and c not in windows:
                        windows[c] = text[max(0, i - 3):i + 4].strip()
            keep = lambda chars: " ".join(sorted(c for c in chars if not c.isspace() and c not in PREFLIGHT_MARKUP))
            code_chars = keep(code - {'"', "'"}).replace(" ", "")
            code_lines = "\n".join("# " + " ".join(code_chars[i:i + 20]) for i in range(0, len(code_chars), 20))
            probe = {**rows[0], "id": "preflight", "headword": rows[0]["headword"], "aliases": [], "related_ids": [],
                     "foreign": "", "text": keep(heads) + "\n\n" + "  ".join(windows[c] for c in sorted(windows))
                     + ("\n\n```python\n" + code_lines + "\n```" if code_lines else ""),
                     "sources": [], "lifespan_label": "", "exact_lookup_target": True}
            entities = {m for row in rows for m in re.findall(r"&#?\w+;", PREFLIGHT_CODE.sub("", row["text"]))}
            # A probe that already passed with the same characters, engine and fonts need not be set again.
            key = hashlib.sha1(json.dumps([module["id"], probe["headword"], probe["text"], sorted(entities),
                                           layout.CODE_DIGEST, font_state], ensure_ascii=False).encode("utf-8"))
            marker = markers / f"{module['id']}-{key.hexdigest()[:16]}.ok"
            used_markers.add(marker.name)
            if marker.is_file():
                skipped += 1
                continue
            before = len(problems)
            failed: list[dict[str, Any]] = []
            items = layout.build_items([probe], failed, include_entry_ids=True)
            require(not failed, f"{module['id']}: preflight probe rejected: {failed}")
            layout.FIGURE_SLOTS.clear()
            report: dict[str, Any] = {}
            layout.build_module(module["id"], [i for i in items if i["kind"] != "see"], temporary, report)
            if report[module["id"]]["missing_glyphs"]:
                found = {c: [r["id"] for r in rows if c in r["headword"] + r["text"]][:5]
                         for c in report[module["id"]]["missing_glyphs"]}
                problems.append(f"{module['id']}: missing PDF characters {found}")
            # Literal entity text (&lt;) must print as written; the HTML engine can decode it once too often.
            if entities:
                probe_text = " ".join(sorted(entities))
                failed = []
                items = layout.build_items([{**probe, "text": probe_text}], failed, include_entry_ids=True)
                layout.FIGURE_SLOTS.clear()
                entity_report: dict[str, Any] = {}
                with tempfile.TemporaryDirectory(dir=out) as entity_dir:
                    pdf = layout.build_module(module["id"], [i for i in items if i["kind"] != "see"], entity_dir, entity_report)
                    with pymupdf.open(pdf) as document:
                        printed = re.sub(r"\s+", "", "".join(page.get_text() for page in document))
                wrong = sorted(e for e in entities if e not in printed)
                if wrong:
                    problems.append(f"{module['id']}: entity text does not print as written: {wrong}")
            if len(problems) == before:
                marker.write_text("ok", encoding="utf-8")
    for stale in markers.glob("*.ok"):
        if stale.name not in used_markers:
            stale.unlink()
    require(not problems, "Preflight failed before rendering: " + "; ".join(problems))
    reused = f"; {skipped} module(s) unchanged since the last passing check" if skipped else ""
    log(f"Preflight: {len(records)} entries, all characters print and copy correctly{reused}")


def render(
    config: dict[str, Any], records: list[dict[str, Any]], sources: list[dict[str, Any]],
    inputs: dict[str, str], *, publication: bool, build_date: str, sample: bool = False, jobs: int | None = None,
) -> list[Path]:
    """One PDF per language: each edition holds only the modules written in that language.

    Sections of all editions are laid out together in `jobs` processes; with `jobs` > 1 the editions are
    then assembled in parallel too, since merging, stamping and saving one edition is single-threaded."""
    preflight(config, records)
    log("Laying out sections")
    prelayout_editions(config, records, jobs)
    module_lang = {module["id"]: module["language"] for module in config["modules"]}
    languages = list(dict.fromkeys(module["language"] for module in config["modules"]))
    tasks = []
    for lang in languages:
        rows = [row for row in records if module_lang[row["module"]] == lang]
        if not rows:
            continue
        edition = {**config, "modules": [m for m in config["modules"] if m["language"] == lang]}
        tasks.append((edition, rows, lang))
    require(tasks, "No entries to render")
    options = {"publication": publication, "build_date": build_date, "sample": sample}
    log(f"Assembling {len(tasks)} edition(s)")
    if jobs and jobs > 1 and len(tasks) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=min(jobs, len(tasks))) as pool:
            futures = [pool.submit(_render_edition_in_process, str(ROOT), edition, rows, sources, inputs, lang, options)
                       for edition, rows, lang in tasks]
            paths = [future.result() for future in futures]
    else:
        paths = [render_edition(edition, rows, sources, inputs, lang=lang, **options) for edition, rows, lang in tasks]
    log("Editions assembled")
    return paths


def _render_edition_in_process(root: str, config, records, sources, inputs, lang, options) -> Path:
    """Worker: a spawned process starts from the module defaults, so the project root is set first."""
    global ROOT
    ROOT = Path(root)
    return render_edition(config, records, sources, inputs, lang=lang, **options)


def prepare_items(config: dict[str, Any], records: list[dict[str, Any]], lang: str):
    """Layout items for one edition: (items without cross-reference stubs, the stubs), with layout state set."""
    configure_layout(config)
    doctor(config)
    failed: list[dict[str, Any]] = []
    renderer_records = [{**row, "sources": [], "lifespan_label": row.get("lifespan_label", ""),
                         "exact_lookup_target": True} for row in records]
    items = layout.build_items(renderer_records, failed, include_entry_ids=True)
    require(not failed, f"Invalid layout input: {failed}")
    for index, item in enumerate(items):
        layout.font_fallbacks(layout.rare_cjk(layout.item_html(index, item)), item["lang"])
    layout.FIGURE_SLOTS.clear()
    xref_label = XREF_HEADING[lang]
    references = sorted((item for item in items if item["kind"] == "see"),
                        key=lambda item: (layout.letter_rank(item["lang"], item["letter"]), item["letter"], item["key"]))
    items = [item for item in items if item["kind"] != "see"]
    for item in references:
        item.update(module=XREF_MODULE, letter=xref_label)
    layout.MODULE_LABEL[XREF_MODULE] = xref_label
    layout.MODULE_LANG[XREF_MODULE] = lang
    return items, references


def prelayout_editions(config: dict[str, Any], records: list[dict[str, Any]], workers: int | None = None) -> None:
    """Lay out every section of every edition in one shared process pool before the editions are assembled."""
    module_lang = {module["id"]: module["language"] for module in config["modules"]}
    out = ROOT / "out" / "prelayout"
    out.mkdir(parents=True, exist_ok=True)
    jobs: dict[str, Any] = {}
    states: list[dict[str, Any]] = []
    for lang in dict.fromkeys(module["language"] for module in config["modules"]):
        rows = [row for row in records if module_lang[row["module"]] == lang]
        if not rows:
            continue
        edition = {**config, "modules": [m for m in config["modules"] if m["language"] == lang]}
        items, references = prepare_items(edition, rows, lang)
        for module in edition["modules"]:
            group = [item for item in items if item["module"] == module["id"]]
            if group:
                jobs[module["id"]] = (group, lang)
        if references:
            jobs[XREF_MODULE + "-" + lang] = (references, lang)
        states.append({name: dict(getattr(layout, name)) if isinstance(getattr(layout, name), dict) else getattr(layout, name)
                       for name in layout.LAYOUT_STATE})
    # Module labels and languages of all editions must be known to every worker.
    merged = states[0]
    for state in states[1:]:
        for key in ("MODULE_LABEL", "MODULE_LANG"):
            merged[key].update(state[key])
    for key in ("MODULE_LABEL", "MODULE_LANG"):
        getattr(layout, key).update(merged[key])
    laid_out = layout.prelayout(jobs, str(out), workers=workers)
    log(f"Sections laid out: {laid_out} new, the rest reused from the cache")


def render_edition(
    config: dict[str, Any], records: list[dict[str, Any]], sources: list[dict[str, Any]],
    inputs: dict[str, str], *, lang: str, publication: bool, build_date: str, sample: bool = False,
) -> Path:
    items, references = prepare_items(config, records, lang)
    xref_label = XREF_HEADING[lang]
    mode = "pub" if publication else "draft"
    destination = ROOT / "release" / "pub" if publication else (ROOT / "out" / "sample" if sample else ROOT / "release")
    destination.mkdir(parents=True, exist_ok=True)
    stem = edition_stem(config["book"].get("file_prefix") or config["book"]["slug"], lang)
    pdf_path = destination / f"{stem}.pdf"
    # The file name has no input hash, so a draft of the same day replaces the previous draft.
    # A publication set is never overwritten; its input hash is recorded in the report.
    require(not (publication and pdf_path.exists()),
            f"Output already exists; preserve the existing output set before rebuilding: {pdf_path}")
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="render-", dir=out) as temporary:
        work = Path(temporary)
        parts = out / "prelayout"  # holds the cached section layouts that prelayout_editions made in parallel
        report: dict[str, Any] = {}
        cover = work / "front.pdf"
        front_matter(config, cover, lang=lang, publication=publication, build_date=build_date)
        with pymupdf.open(cover) as front:
            cover_notice = front.metadata["subject"]
            book = pymupdf.open()
            book.insert_pdf(front)
        toc = [[1, COVER_HEADING[lang], 1]]
        article_pages = {}
        for module in config["modules"]:
            group = [item for item in items if item["module"] == module["id"]]
            if not group:
                continue
            module_pdf = layout.build_module(module["id"], group, str(parts), report, page_offset=book.page_count - 1)
            info = report[module["id"]]
            require(not info["missing_glyphs"], f'Missing PDF characters: {info["missing_glyphs"]!r}')
            with pymupdf.open(module_pdf) as section:
                offset = book.page_count
                toc.extend([[level, BODY_HEADING[lang] if level == 1 else title, page + offset]
                            for level, title, page in section.get_toc()])
                book.insert_pdf(section)
            article_pages.update({key: page + offset for key, page in info["entry_pages"].items()})
        if references:
            xref_pdf = layout.build_module(XREF_MODULE, references, str(parts), report, page_offset=book.page_count - 1)
            require(not report[XREF_MODULE]["missing_glyphs"],
                    f'Missing PDF characters: {report[XREF_MODULE]["missing_glyphs"]!r}')
            with pymupdf.open(xref_pdf) as section:
                toc.append([1, xref_label, book.page_count + 1])
                book.insert_pdf(section)
        index_start = book.page_count + 1
        index_entries = layout.append_index(book, items, article_pages, lang, INDEX_HEADING[lang], INDEX_MODULE)
        require(index_entries == len(records), f"Index omitted entries: {index_entries} of {len(records)}")
        toc.append([1, INDEX_HEADING[lang], index_start])
        index_end = book.page_count
        back = work / "back.pdf"
        back_matter(back)
        with pymupdf.open(back) as back_cover:
            toc.append([1, BACK_HEADING[lang], book.page_count + 1])
            book.insert_pdf(back_cover)
        book.set_toc(toc)
        book.set_metadata({"title": edition_title(config, lang), "subject": mode, "creator": "Specialist Encyclopedia",
                           "keywords": cover_notice})
        layout.fix_text_layer(book)
        book.save(work / "edition.pdf", garbage=4, deflate=True)
        book.close()
        with pymupdf.open(work / "edition.pdf") as result:
            require(result.page_count > 1, "PDF has no article pages")
            for row in records:
                page = result[article_pages[row["id"]] - 1]
                extracted = re.sub(r"\s+", "", page.get_text())
                require(re.sub(r"\s+", "", layout.display_headword(row["headword"])) in extracted,
                        f"Headword missing from PDF text layer: {row['id']}")
            pages = result.page_count
        (work / "edition.pdf").replace(pdf_path)
    source_map = {source["id"]: source for source in sources}
    credits = destination / f"{stem}-CREDITS.tsv"
    with credits.open("w", encoding="utf-8", newline="") as stream:
        fields = ["entry_id", "headword", "source_id", "title", "publisher", "locator", "snapshot", "article", "checked_at", "license"]
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        for row in records:
            for source_id in row["source_ids"]:
                source = source_map[source_id]
                writer.writerow({"entry_id": row["id"], "headword": row["headword"], "source_id": source_id,
                                 **{key: source.get(key, "") for key in fields[3:]}})
    write_json(destination / f"{stem}-report.json", {
        "mode": mode, "language": lang, "date": build_date, "pdf_sha256": sha256(pdf_path),
        "credits_sha256": sha256(credits),
        "entries": len(records), "pages": pages, "entry_pages": article_pages,
        "index_entries": index_entries, "index_start": index_start, "index_end": index_end,
        "back_cover_page": pages, "inputs": inputs,
    })
    return pdf_path


def canonical_data(config: dict, inputs: dict[str, str]) -> list[Path]:
    """The canonical entries and sources files, only when this build actually used them."""
    paths = [local_path(config["paths"][key]) for key in ("entries", "sources")]
    return [path for path in paths if str(path.relative_to(ROOT)) in inputs]


def post_update_clean(config: dict, paths: list[Path], inputs: dict[str, str], publication: bool) -> None:
    mode = "pub" if publication else "draft"
    destination = r"release\pub" if publication else "release"
    lines = ["# 마지막 렌더링", "", f"`{destination}`", ""]
    languages = set()
    for pdf in paths:
        report = json.loads(pdf.with_name(pdf.stem + "-report.json").read_text(encoding="utf-8"))
        credits = pdf.with_name(pdf.stem + "-CREDITS.tsv")
        require(isinstance(report, dict) and report.get("language") in LANGUAGES
                and report.get("mode") == mode and report.get("inputs") == inputs
                and report.get("pdf_sha256") == sha256(pdf)
                and report.get("credits_sha256") == sha256(credits), f"Release mismatch: {pdf.name}")
        with pymupdf.open(pdf) as doc:
            require(doc.page_count == report["pages"], f"Page count mismatch: {pdf.name}")
        languages.add(report["language"])
        lines.append(f'- `{pdf.name}`: {report["entries"]}개 항목, {report["pages"]}쪽, SHA-256 `{report["pdf_sha256"]}`')
    require(paths, "No release files")
    log("Packing release PDFs, reports and credits")
    release_archives = assets.pack_release(paths)
    restore_assets(config)  # a folder cleaned by an earlier render is completed before it is packed again
    working, working_inputs = working_files()
    data = canonical_data(config, inputs)
    archives = assets.pack(ROOT, doctor(config), {**inputs, **working_inputs}, local_path(config["paths"]["figures"]),
                          data + working)
    lines.extend(["", *(f"- `{assets.ARCHIVES}\\{archive.name}` SHA-256: `{sha256(archive)}`" for archive in archives), ""])
    lines.extend([*(f"- `{archive.relative_to(ROOT)}` SHA-256: `{sha256(archive)}`"
                    for archive in release_archives), ""])
    docs = local_path("docs")
    docs.mkdir(exist_ok=True)
    latest = docs / "last-render.md"
    require(not latest.is_symlink(), "Linked render log")
    latest.write_text("\n".join(lines), encoding="utf-8")
    if publication:
        remove_review_outputs(config["book"].get("file_prefix") or config["book"]["slug"], languages)
    figures = local_path(config["paths"]["figures"])
    packed = {key: digest for key, digest in inputs.items()
              if key.endswith(".svg") and (ROOT / key).resolve().parent == figures}
    packed.update({str(path.relative_to(ROOT)): inputs[str(path.relative_to(ROOT))] for path in data})
    packed.update(working_inputs)
    removed = remove_packed(config, packed)
    out = ROOT / "out"
    cache = out / "prelayout"
    pruned = 0
    if cache.is_dir() and not cache.is_symlink():
        pruned = layout.prune_cache(str(cache))  # keep the sections this build used; the next render reuses them
    if out.is_dir() and not any(out.iterdir()):
        out.rmdir()
    summary = ", ".join(f"{count} from {folder}" for folder, count in removed.items()) or "none"
    log(f"post-update-clean: {len(archives)} archive(s) in {assets.ARCHIVES}, {latest.name}; packed files removed: {summary}; "
        f"{pruned} stale cache file(s) removed")


# Not committed and not needed to render: packed with the render assets, restored to edit or merge.
WORKING_FOLDERS = ((Path("scripts") / "figs", "*.py"), (Path("drafts") / "first-edition", "*"),
                   (Path("docs"), "*.jsonl"), (Path("docs") / "headwords", "*.jsonl"))


def asset_folders(config: dict) -> list[tuple[Path, str]]:
    """Every folder whose files live in the 7z archives between renders, with the files it packs."""
    return [(local_path(config["paths"]["fonts"]), "*"), (local_path(config["paths"]["figures"]), "*.svg"), (local_path(config["paths"]["entries"]).parent, "*.jsonl"),
            *((ROOT / folder, pattern) for folder, pattern in WORKING_FOLDERS)]


def restore_assets(config: dict) -> int:
    """Bring back the packed files of every cleaned folder (see assets.restore); returns the number added."""
    return sum(assets.restore(ROOT, folder, pattern) for folder, pattern in asset_folders(config))


def working_files() -> tuple[list[Path], dict[str, str]]:
    paths = [path for folder, pattern in WORKING_FOLDERS for path in assets.files(ROOT / folder, pattern)]
    return paths, {str(path.relative_to(ROOT)): sha256(path) for path in paths}


def remove_packed(config: dict, packed: dict[str, str]) -> dict[str, int]:
    """Delete each file whose exact content the archive now holds and mark its folder as cleaned. Only
    the 7z archives are committed. A file changed since it was hashed stays, as do the gallery script and
    files no folder packs."""
    removed: dict[str, int] = {}
    for key, digest in packed.items():
        path = ROOT / key
        if path.is_file() and not path.is_symlink() and sha256(path) == digest:
            path.unlink()
            folder = str(path.parent.relative_to(ROOT))
            removed[folder] = removed.get(folder, 0) + 1
    for folder, _ in asset_folders(config):
        if str(folder.relative_to(ROOT)) in removed:
            assets.mark(folder)
            cache = folder / "__pycache__"
            if cache.is_dir() and not cache.is_symlink():
                shutil.rmtree(cache)
    gallery = local_path(config["paths"]["figures"]) / "svg-gallery.html"
    if gallery.is_file() and not gallery.is_symlink():
        gallery.unlink()
    return removed


def remove_review_outputs(prefix: str, languages: set[str]) -> None:
    folder = ROOT / "release"
    require(folder.resolve() == folder, "Linked draft directory")
    for lang in sorted(languages):
        stem = edition_stem(prefix, lang)
        file = folder / f"{stem}-report.json"
        pdf, credits = folder / f"{stem}.pdf", folder / f"{stem}-CREDITS.tsv"
        if not file.is_file() or file.is_symlink():
            continue
        report = json.loads(file.read_text(encoding="utf-8"))
        if (not isinstance(report, dict) or report.get("mode") != "draft" or report.get("language") != lang
                or not all(p.is_file() and not p.is_symlink() for p in (pdf, credits))
                or report.get("credits_sha256") != sha256(credits) or report.get("pdf_sha256") != sha256(pdf)):
            print(f"Retained unverified draft: {file.name}", file=sys.stderr)
            continue
        for path in (pdf, credits, file):
            path.unlink()
        print(f"Removed review set: {stem}")


LANGUAGE_NAMES = {"ko": "Korean", "en": "English", "ja": "Japanese"}


def edition_stem(prefix: str, lang: str) -> str:
    """Release file name without extension: <prefix>_<Language>_Edition_pub."""
    return f"{prefix}_{LANGUAGE_NAMES[lang]}_Edition_pub"


def clean() -> None:
    out = ROOT / "out"
    cache = out / "prelayout"
    if cache.is_dir() and not cache.is_symlink():
        shutil.rmtree(cache)  # the generated section-layout cache; the next render lays out every section again
    require(not out.exists() or not any(out.iterdir()),
            "out contains files. Review each exact path; automatic recursive cleanup is disabled.")
    if out.exists():
        out.rmdir()
    print("No temporary render files remain. Inputs, fonts, evidence and release files were preserved.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["doctor", "validate", "prepare-review", "render", "clean", "pack", "restore"])
    parser.add_argument("--config", default="encyclopedia.toml")
    parser.add_argument("--records")
    parser.add_argument("--sources")
    parser.add_argument("--comparisons", default=r"sources\private\comparisons.jsonl")
    parser.add_argument("--sample", action="store_true", help="Use layout fixtures, never publication content")
    parser.add_argument("--publish", action="store_true", help="Require all publication checks and exact-input approval")
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--jobs", type=int, default=4,
                        help="Processes for section layout; with more than one, the editions are assembled in parallel")
    args = parser.parse_args(argv)
    try:
        date.fromisoformat(args.date)
        require(not (args.sample and args.publish), "--sample cannot be combined with --publish")
        if args.command == "clean":
            clean()
            return 0
        config_path = local_path(args.config)
        config = read_config(config_path)
        require(args.jobs >= 1, "--jobs must be positive")
        restored = restore_assets(config)  # post-update-clean packs and removes these folders after each render
        if restored:
            print(f"Restored {restored} file(s) from {assets.ARCHIVES}")
        if args.command == "restore":
            print("Figures, figure scripts, drafts and canonical data are available: "
                  + ", ".join(str(folder.relative_to(ROOT)) for folder, _ in asset_folders(config)))
            return 0
        if args.command == "pack":
            data = [local_path(config["paths"][key]) for key in ("entries", "sources")]
            inputs = fingerprint(config, data)
            working, working_inputs = working_files()
            print(*assets.pack(ROOT, doctor(config), {**inputs, **working_inputs}, local_path(config["paths"]["figures"]),
                              canonical_data(config, inputs) + working))
            return 0
        if args.command == "doctor":
            doctor(config)
            print(f"Bundled OFL fonts available; Python {sys.version.split()[0]}; PyMuPDF {pymupdf.VersionBind}")
            return 0
        require(not (args.sample and (args.records or args.sources)), "--sample chooses both example inputs")
        records_path = local_path(r"tests\examples\entries.jsonl" if args.sample else args.records or config["paths"]["entries"])
        sources_path = local_path(r"tests\examples\sources.jsonl" if args.sample else args.sources or config["paths"]["sources"])
        records, sources = read_jsonl(records_path), read_jsonl(sources_path)
        comparisons_path = local_path(args.comparisons)
        comparisons = read_jsonl(comparisons_path) if comparisons_path.is_file() else []
        publication = args.publish or args.command == "prepare-review"
        validate(config, records, sources, publication=publication, comparisons=comparisons)
        doctor(config)
        inputs = fingerprint(config, [config_path, records_path, sources_path] +
                             ([comparisons_path] if comparisons_path.is_file() else []))
        review_path = local_path(config["paths"]["review"])
        if args.command == "prepare-review":
            require(not review_path.exists(), f"Review already exists; preserve it before preparing another: {review_path}")
            write_json(review_path, {"schema_version": 1, "inputs": inputs, "ready_for_publication": False,
                                    "pending_checks": REVIEW_CHECKS, "reviewer": "", "reviewed_at": "",
                                    "checks": {key: False for key in REVIEW_CHECKS}})
            print(f"Unapproved review template: {review_path}")
        elif args.command == "render":
            if args.publish:
                review = json.loads(review_path.read_text(encoding="utf-8"))
                require(isinstance(review, dict), "Publication review must be a JSON object")
                check_review(review, inputs)
            with render_lock():
                paths = render(config, records, sources, inputs, publication=args.publish, build_date=args.date,
                               sample=args.sample, jobs=args.jobs)
                for path in paths:
                    print(path)
                if not args.sample:
                    post_update_clean(config, paths, inputs, args.publish)
        else:
            print(f"Valid: {len(records)} entries; publication checks: {publication}")
        return 0
    except (WorkflowError, OSError, ValueError, tomllib.TOMLDecodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
