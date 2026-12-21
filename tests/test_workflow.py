from copy import deepcopy
from datetime import date
from pathlib import Path
import json
import re
import shutil
import tempfile
import unittest
from unittest.mock import patch

import pymupdf

from encyclopedia import layout
from encyclopedia import workflow as w


def setUpModule():
    # post-update-clean packs and removes figures and data after a real render; the tests copy and read them.
    w.restore_assets(w.read_config(w.ROOT / "encyclopedia.toml"))


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.config = w.read_config(w.ROOT / "encyclopedia.toml")
        self.records = w.read_jsonl(w.ROOT / "tests" / "examples" / "entries.jsonl")
        self.sources = w.read_jsonl(w.ROOT / "tests" / "examples" / "sources.jsonl")

    def approved_inputs(self):
        for row in self.records:
            row["sample"] = False
            row["review_status"] = "approved"
        self.sources[0]["rights_verified"] = True
        self.config["book"]["text_license"] = "Test-only original material"

    def test_examples_are_valid_drafts_but_not_publication_content(self):
        w.validate(self.config, self.records, self.sources)
        with self.assertRaisesRegex(w.WorkflowError, "samples cannot be published"):
            w.validate(self.config, self.records, self.sources, publication=True)

    def test_references_and_duplicate_identity_are_rejected(self):
        cases = [
            ("source_ids", ["missing"], "unknown source"),
            ("related_ids", ["missing"], "dangling"),
        ]
        for field, value, message in cases:
            with self.subTest(field=field):
                rows = deepcopy(self.records)
                rows[0][field] = value
                with self.assertRaisesRegex(w.WorkflowError, message):
                    w.validate(self.config, rows, self.sources)
        rows = deepcopy(self.records)
        rows.append({**rows[0], "id": "ANOTHER-ID"})
        with self.assertRaisesRegex(w.WorkflowError, "duplicate headword"):
            w.validate(self.config, rows, self.sources)

    def test_publication_requires_approval_rights_and_license(self):
        self.approved_inputs()
        w.validate(self.config, self.records, self.sources, publication=True)
        for target, key, value, message in [
            (self.records[0], "review_status", "draft", "not approved"),
            (self.sources[0], "rights_verified", False, "rights"),
            (self.config["book"], "text_license", "", "text_license"),
        ]:
            original = target[key]
            target[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(w.WorkflowError, message):
                w.validate(self.config, self.records, self.sources, publication=True)
            target[key] = original

    def test_copy_gate_requires_each_same_language_source_pair(self):
        self.approved_inputs()
        self.sources[0].update(kind="external", locator="https://example.org/test")
        with self.assertRaisesRegex(w.WorkflowError, "Missing same-language"):
            w.validate(self.config, self.records, self.sources, publication=True)
        comparisons = [{"entry_id": row["id"], "source_id": "SAMPLE", "language": "ko", "text": row["text"]}
                       for row in self.records]
        with self.assertRaisesRegex(w.WorkflowError, "Copy gate failed"):
            w.validate(self.config, self.records, self.sources, publication=True, comparisons=comparisons)

    def test_review_is_bound_to_exact_inputs_and_every_check(self):
        inputs = {"records.jsonl": "a" * 64}
        review = {"schema_version": 1, "inputs": inputs, "ready_for_publication": True,
                  "pending_checks": [], "reviewer": "Test reviewer", "reviewed_at": date.today().isoformat(),
                  "checks": {key: True for key in w.REVIEW_CHECKS}}
        w.check_review(review, inputs)
        with self.assertRaisesRegex(w.WorkflowError, "stale"):
            w.check_review(review, {"records.jsonl": "b" * 64})
        review["checks"][w.REVIEW_CHECKS[0]] = False
        with self.assertRaisesRegex(w.WorkflowError, "every"):
            w.check_review(review, inputs)

    def test_unsupported_math_and_figure_paths_are_rejected(self):
        for body, message in [(r"\(\unsupported{x}\)", "unsupported LaTeX"),
                              (r"\(\)", "math"),
                              ("![caption](figure:../outside)", "invalid figure"),
                              ("inline `code` text", "inline backticks"),
                              ("```js\nx = 1\n```", "use ```python"),
                              ("```python\n" + "x" * 49 + "\n```", "must fit")]:
            with self.subTest(body=body):
                rows = deepcopy(self.records)
                rows[0]["text"] = body
                with self.assertRaisesRegex(w.WorkflowError, message):
                    w.validate(self.config, rows, self.sources)
        with self.assertRaisesRegex(w.WorkflowError, "inside"):
            w.local_path(w.ROOT.parent / "outside.jsonl")

    def test_fingerprint_detects_layout_and_font_changes(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)):
            for name in ("fonts", "figures", "encyclopedia", "scripts"):
                (w.ROOT / name).mkdir()
            source = w.ROOT / "records.jsonl"
            source.write_text("test", encoding="utf-8")
            font = w.ROOT / "fonts" / "font.ttf"
            font.write_bytes(b"font version 1")
            engine = w.ROOT / "encyclopedia" / "layout.py"
            engine.write_text("version = 1", encoding="utf-8")
            first = w.fingerprint(self.config, [source])
            font.write_bytes(b"font version 2")
            second = w.fingerprint(self.config, [source])
            engine.write_text("version = 2", encoding="utf-8")
            third = w.fingerprint(self.config, [source])
            self.assertNotEqual(first, second)
            self.assertNotEqual(second, third)

    def test_publication_cli_roundtrip_in_an_isolated_test_project(self):
        self.approved_inputs()
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)):
            self.config["paths"]["entries"] = r"data\entries.jsonl"
            original_root = Path(__file__).resolve().parents[1]
            shutil.copytree(original_root / "fonts", w.ROOT / "fonts")
            shutil.copytree(original_root / "figures", w.ROOT / "figures")
            shutil.copytree(original_root / "encyclopedia", w.ROOT / "encyclopedia",
                            ignore=shutil.ignore_patterns("__pycache__"))
            for name in ("pyproject.toml", "uv.lock", "LICENSE"):
                shutil.copyfile(original_root / name, w.ROOT / name)
            config_path = w.ROOT / "encyclopedia.toml"
            shutil.copyfile(original_root / "encyclopedia.toml", config_path)
            config_path.write_text(config_path.read_text(encoding="utf-8").replace(
                'text_license = ""', 'text_license = "Test-only original material"'), encoding="utf-8")
            (w.ROOT / "data").mkdir()
            for name, rows in (("entries", self.records), ("sources", self.sources)):
                (w.ROOT / "data" / f"{name}.jsonl").write_text(
                    "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            self.assertEqual(w.main(["prepare-review"]), 0)
            review_path = w.ROOT / "data" / "publication-review.json"
            review = json.loads(review_path.read_text(encoding="utf-8"))
            self.assertIs(review["ready_for_publication"], False)
            self.assertEqual(w.main(["render", "--publish"]), 1)
            self.assertFalse((w.ROOT / "release").exists())
            review.update(ready_for_publication=True, reviewer="Automated test fixture, not user approval",
                          reviewed_at=date.today().isoformat(), pending_checks=[],
                          checks={key: True for key in w.REVIEW_CHECKS})
            w.write_json(review_path, review)
            self.assertEqual(w.main(["render", "--publish"]), 0)
            destination = w.ROOT / "release" / "pub"
            self.assertEqual(len(list(destination.glob("*.pdf"))), 1)
            self.assertEqual(len(list(destination.glob("*-CREDITS.tsv"))), 1)
            report_path = next(destination.glob("*-report.json"))
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(report["pdf_sha256"], w.sha256(next(destination.glob("*.pdf"))))
            self.assertEqual(report["entries"], 2)
            self.assertEqual(report["credits_sha256"], w.sha256(next(destination.glob("*-CREDITS.tsv"))))
            log = (w.ROOT / "docs" / "last-render.md").read_text(encoding="utf-8")
            self.assertIn(report["pdf_sha256"], log)
            self.assertIn(r"`release\pub`", log)
            self.assertTrue((w.ROOT / "7z" / "fonts.7z").is_file())
            with pymupdf.open(next(destination.glob("*.pdf"))) as document:
                bookmarks = document.get_toc()
                self.assertEqual(bookmarks[-3][0:2], [1, "상호 참조"])
                self.assertEqual(bookmarks[-2][0:2], [1, "색인"])
                self.assertEqual(bookmarks[-1][0:2], [1, "뒷표지"])
                xref_start, index_start = bookmarks[-3][2], bookmarks[-2][2]
                self.assertEqual(report["back_cover_page"], document.page_count)
                self.assertEqual(report["index_end"], document.page_count - 1)
                self.assertEqual(document[0].get_pixmap().pixel(10, 10), document[-1].get_pixmap().pixel(10, 10))
                self.assertIn("K/A Press", document[-1].get_text())
                self.assertIn("Knowledge,Architected.", re.sub(r"\s+", "", document[-1].get_text()))
                pages = [i + 1 for i, page in enumerate(document)
                         if "레이아웃견본→" in re.sub(r"\s+", "", page.get_text())]
                self.assertTrue(pages)
                self.assertTrue(all(xref_start <= page < index_start for page in pages))
                index_text = re.sub(r"\s+", "", document[index_start - 1].get_text())
                self.assertIn("수식견본(Formulasample)", index_text)
                self.assertIn("조판견본(Layoutsample)", index_text)
                self.assertEqual({link["page"] + 1 for link in document[index_start - 1].get_links()},
                                 set(report["entry_pages"].values()))
            w.clean()
            self.assertEqual(w.main(["render", "--publish"]), 1)
            self.assertTrue((w.ROOT / "out" / "prelayout").exists())

    def test_english_module_footer_preserves_korean_label(self):
        config = deepcopy(self.config)
        config["modules"][0]["language"] = "en"
        w.configure_layout(config)
        with pymupdf.open() as document:
            page = document.new_page(width=layout.PAGE_W, height=layout.PAGE_H)
            font = layout._measure_font(layout.FONTS["en"][3])
            layout.draw_footer(page, font, "CS")
            layout.fix_text_layer(document)
            self.assertIn("컴퓨터과학", re.sub(r"\s+", "", page.get_text()))

    def test_render_makes_one_edition_per_language(self):
        config = deepcopy(self.config)
        config["modules"] = [{"id": "CS", "label": "컴퓨터 과학", "language": "ko"},
                             {"id": "CS-EN", "label": "Computer Science", "language": "en"}]
        rows = [dict(self.records[0], id="a", module="CS"), dict(self.records[0], id="b", module="CS-EN")]
        with patch.object(w, "render_edition", side_effect=lambda c, r, *a, lang, **k: (lang, [m["id"] for m in c["modules"]],
                                                                                       [x["id"] for x in r])):
            editions = w.render(config, rows, [], {}, publication=False, build_date="2026-01-01")
        self.assertEqual(editions, [("ko", ["CS"], ["a"]), ("en", ["CS-EN"], ["b"])])

    def test_foreign_name_equal_to_headword_is_not_repeated(self):
        self.assertEqual(layout.foreign_html({"head": "Angular", "foreign": "angular"}), "")
        self.assertIn("(Amazon Web Services)", layout.foreign_html({"head": "AWS", "foreign": "Amazon Web Services"}))

    def test_draft_render_log_names_the_actual_release_directory(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)), \
             patch.object(w, "doctor", return_value={}), patch.object(w.assets, "pack") as pack, \
             patch.object(w, "working_files", return_value=([], {})), \
             patch.object(w, "restore_assets", return_value=0):
            destination = w.ROOT / "release"
            destination.mkdir()
            pdf = destination / "edition.pdf"
            with pymupdf.open() as document:
                document.new_page()
                document.save(pdf)
            credits = destination / "edition-CREDITS.tsv"
            credits.write_text("credits", encoding="utf-8")
            inputs = {"data/entries.jsonl": "a" * 64}
            w.write_json(destination / "edition-report.json", {
                "mode": "draft", "language": "ko", "pages": 1, "entries": 1, "inputs": inputs,
                "pdf_sha256": w.sha256(pdf), "credits_sha256": w.sha256(credits)})
            archive = w.ROOT / "7z" / "data.7z"
            archive.parent.mkdir()
            archive.write_bytes(b"archive")
            pack.return_value = [archive]
            w.post_update_clean(self.config, [pdf], inputs, False)
            self.assertIn("`release`", (w.ROOT / "docs" / "last-render.md").read_text(encoding="utf-8"))
            self.assertTrue((destination / "tasklog.7z").is_file())
            self.assertTrue((destination / "release_pub.7z").is_file())

    def test_release_archives_replace_stale_members_and_use_flat_names(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            pdfs = [destination / f"{lang}.pdf" for lang in ("ko", "en")]
            for pdf in pdfs:
                pdf.write_bytes(b"PDF fixture")
                pdf.with_name(pdf.stem + "-report.json").write_text("{}", encoding="utf-8")
                pdf.with_name(pdf.stem + "-CREDITS.tsv").write_text("credits", encoding="utf-8")
            w.assets.pack_release(pdfs)
            archives = w.assets.pack_release(pdfs[:1])
            for archive, expected in zip(archives, ({"ko-report.json", "ko-CREDITS.tsv"}, {"ko.pdf"})):
                restored = destination / (archive.stem + "-restored")
                result = w.assets.subprocess.run(
                    [w.assets._tool(), "x", str(archive), f"-o{restored}", "-y"],
                    stdout=w.assets.subprocess.DEVNULL, check=True)
                self.assertEqual(result.returncode, 0)
                self.assertEqual({str(p.relative_to(restored)) for p in restored.rglob("*") if p.is_file()},
                                 expected)
            self.assertTrue(all(pdf.is_file() for pdf in pdfs))

    def test_release_archive_failure_preserves_existing_archives_and_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary)
            pdf = destination / "ko.pdf"
            for file in (pdf, destination / "ko-report.json", destination / "ko-CREDITS.tsv"):
                file.write_bytes(b"source")
            archives = [destination / name for name in ("tasklog.7z", "release_pub.7z")]
            for archive in archives:
                archive.write_bytes(b"previous")
            failed = w.assets.subprocess.CompletedProcess([], 2)
            with patch.object(w.assets.subprocess, "run", return_value=failed), \
                 self.assertRaisesRegex(ValueError, "Release 7-Zip"):
                w.assets.pack_release([pdf])
            self.assertTrue(all(archive.read_bytes() == b"previous" for archive in archives))
            self.assertEqual(pdf.read_bytes(), b"source")

    def test_figure_archive_packs_and_restores_scripts_without_deleting_other_archives(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            figure = root / "figures" / "example.svg"
            script = root / "scripts" / "figs" / "batch_01.py"
            for path, content in ((figure, "<svg/>"), (script, "FIGURE_MAKERS = {}")):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            backup = root / "7z" / "headwords.7z"
            backup.parent.mkdir()
            backup.write_bytes(b"separate backup")
            inputs = {str(path.relative_to(root)): w.assets.digest(path) for path in (figure, script)}

            archives = w.assets.pack(root, {}, inputs, figure.parent, [script])
            self.assertEqual([path.name for path in archives], ["figures.7z"])
            self.assertEqual(backup.read_bytes(), b"separate backup")
            script.write_text("outdated", encoding="utf-8")
            w.assets.subprocess.run([w.assets._tool(), "a", str(root / "7z" / "scripts.7z"),
                                     str(script.relative_to(root))], cwd=root,
                                    stdout=w.assets.subprocess.DEVNULL, check=True)
            script.unlink()
            self.assertEqual(w.assets.restore(root, script.parent, "*.py"), 1)
            self.assertEqual(w.assets.digest(script), inputs[str(script.relative_to(root))])
            self.assertEqual(figure.read_text(encoding="utf-8"), "<svg/>")

    def test_figure_scripts_restore_from_legacy_archive(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            figure = root / "figures" / "example.svg"
            script = root / "scripts" / "figs" / "batch_01.py"
            for path, content in ((figure, "<svg/>"), (script, "legacy")):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            archive_dir = root / "7z"
            archive_dir.mkdir()
            for name, member in (("figures.7z", figure), ("scripts.7z", script)):
                w.assets.subprocess.run([w.assets._tool(), "a", str(archive_dir / name),
                                         str(member.relative_to(root))], cwd=root,
                                        stdout=w.assets.subprocess.DEVNULL, check=True)
            script.unlink()
            self.assertEqual(w.assets.restore(root, script.parent, "*.py"), 1)
            self.assertEqual(script.read_text(encoding="utf-8"), "legacy")

    def test_post_update_clean_removes_packed_figures_and_keeps_used_cache(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)), \
             patch.object(w, "doctor", return_value={}), patch.object(w.assets, "pack") as pack, \
             patch.object(w, "working_files", return_value=([], {})), \
             patch.object(w, "restore_assets", return_value=0), \
             patch.object(layout, "USED_PARTS", set()):
            destination = w.ROOT / "release"
            destination.mkdir()
            pdf = destination / "edition.pdf"
            with pymupdf.open() as document:
                document.new_page()
                document.save(pdf)
            credits = destination / "edition-CREDITS.tsv"
            credits.write_text("credits", encoding="utf-8")
            figures = w.ROOT / "figures"
            figures.mkdir()
            packed, redrawn, script = figures / "a.svg", figures / "b.svg", figures / "svg-gallery.ps1"
            for path in (packed, redrawn, script):
                path.write_text("<svg/>", encoding="utf-8")
            inputs = {"data/entries.jsonl": "a" * 64, r"figures\a.svg": w.sha256(packed), r"figures\b.svg": w.sha256(redrawn)}
            redrawn.write_text("<svg>new</svg>", encoding="utf-8")
            parts = w.ROOT / "out" / "prelayout" / "parts"
            parts.mkdir(parents=True)
            used, stale = parts / "CS_A-A_used.pdf", parts / "CS_B-B_old.pdf"
            for path in (used, used.with_suffix(".json"), stale, stale.with_suffix(".json")):
                path.write_bytes(b"x")
            layout.USED_PARTS.add(w.os.path.normcase(w.os.path.abspath(used)))
            w.write_json(destination / "edition-report.json", {
                "mode": "draft", "language": "ko", "pages": 1, "entries": 1, "inputs": inputs,
                "pdf_sha256": w.sha256(pdf), "credits_sha256": w.sha256(credits)})
            archive = w.ROOT / "7z" / "data.7z"
            archive.parent.mkdir()
            archive.write_bytes(b"archive")
            pack.return_value = [archive]
            w.post_update_clean(self.config, [pdf], inputs, False)
            self.assertFalse(packed.exists())
            self.assertTrue(redrawn.exists())
            self.assertTrue(script.exists())
            self.assertTrue(used.exists() and used.with_suffix(".json").exists())
            self.assertFalse(stale.exists() or stale.with_suffix(".json").exists())

    def test_section_cache_key_follows_figure_content(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(layout, "FIGURES", temporary):
            figure = Path(temporary) / "steps.svg"
            figure.write_text("<svg/>", encoding="utf-8")
            items = [{"module": "CS", "letter": "A", "text": "![x](figure:steps)", "head": "A"}]
            before = layout.part_path(temporary, items, "ko")
            figure.write_text("<svg><rect/></svg>", encoding="utf-8")
            self.assertNotEqual(before, layout.part_path(temporary, items, "ko"))

    def test_render_lock_refuses_a_second_running_render(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)):
            with w.render_lock():
                with self.assertRaisesRegex(w.WorkflowError, "Another render is running"):
                    w.render_lock().__enter__()
            (w.ROOT / "out" / "render.lock").write_text("999999999", encoding="utf-8")  # stopped render
            with w.render_lock():
                pass
            self.assertFalse((w.ROOT / "out" / "render.lock").exists())

    def test_release_removes_only_verified_review_sets_for_published_language(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(w, "ROOT", Path(temp)):
            folder = w.ROOT / "release"
            folder.mkdir(parents=True)
            for lang in ("ko", "en"):
                stem = w.edition_stem("cs-algo", lang)
                pdf, credits = folder / (stem + ".pdf"), folder / (stem + "-CREDITS.tsv")
                pdf.write_bytes(b"review")
                credits.write_bytes(b"credits")
                w.write_json(folder / (stem + "-report.json"), {
                    "mode": "draft", "language": lang, "pdf_sha256": w.sha256(pdf),
                    "credits_sha256": w.sha256(credits)})
            w.remove_review_outputs("cs-algo", {"ko"})
            self.assertEqual(len(list(folder.iterdir())), 3)
            credits.write_bytes(b"changed")
            w.remove_review_outputs("cs-algo", {"en"})
            self.assertEqual(len(list(folder.iterdir())), 3)
            self.assertTrue(pdf.exists())

    def test_clean_never_deletes_unreviewed_files(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(w, "ROOT", Path(temporary)):
            out = w.ROOT / "out"
            out.mkdir()
            evidence = out / "evidence.txt"
            evidence.write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(w.WorkflowError, "contains files"):
                w.clean()
            self.assertEqual(evidence.read_text(encoding="utf-8"), "keep")

    def test_korean_body_lines_have_more_space_without_changing_english(self):
        w.configure_layout(self.config)
        self.assertIn("line-height: 9.4pt", layout.css("ko"))
        self.assertIn("line-height: 8.2pt", layout.css("en"))
        self.assertIn("margin-top: 4pt; line-height: 9pt", layout.css("ko"))
        self.assertIn("margin-top: 3pt; line-height: 8.2pt", layout.css("en"))
        row = dict(self.records[0], id="spacing", headword="행간 검사", foreign="", aliases=[],
                   text="줄과 줄 사이가 붙어 보이지 않도록 한국어 문장을 여러 줄로 배치한다. " * 8)
        items = layout.build_items([row], [], include_entry_ids=True)
        with tempfile.TemporaryDirectory() as temporary:
            pdf = layout.build_module("CS", items, temporary, {})
            with pymupdf.open(pdf) as doc:
                lines = [line["bbox"][1] for block in doc[0].get_text("dict")["blocks"]
                         for line in block.get("lines", []) if line["bbox"][0] < 40 and line["bbox"][1] > 110]
                self.assertGreaterEqual(len(lines), 3)
                for before, after in zip(lines, lines[1:]):
                    self.assertAlmostEqual(after - before, 9.4, delta=0.1)

    def test_code_background_does_not_cover_a_following_column_heading(self):
        w.configure_layout(self.config)
        code_css = layout.css("ko")
        container = re.search(r"div\.code\s*\{([^}]+)\}", code_css).group(1)
        lines = re.search(r"\.code p\s*\{([^}]+)\}", code_css).group(1)
        self.assertNotIn("background-color", container)
        self.assertNotIn("padding", container)
        self.assertIn("padding: 0 3pt", lines)
        rows = [dict(self.records[0], id="before", headword="가비지 컬렉션", aliases=[],
                     text="앞 항목이다.\n\n```python\n" + "\n".join(f"value_{i} = {i}" for i in range(105)) + "\n```"),
                dict(self.records[0], id="target", headword="가산 증가/곱셈 감소", aliases=[],
                     foreign="Additive increase/multiplicative decrease", text="다음 항목의 첫 문장이다.")]
        items = layout.build_items(rows, [], include_entry_ids=True)
        with tempfile.TemporaryDirectory() as temporary:
            report = {}
            pdf = layout.build_module("CS", items, temporary, report)
            with pymupdf.open(pdf) as doc:
                page = doc[report["CS"]["entry_pages"]["target"] - 1]
                words = page.get_text("words")
                heading = [word for word in words if word[1] > 50 and word[4] in ("가산", "증가/곱셈", "감소")]
                self.assertEqual(len(heading), 3)
                self.assertGreaterEqual(heading[0][0], layout.COLS[1].x0)
                self.assertLess(heading[0][0], layout.COLS[2].x0)
                self.assertTrue(all(right[0] - left[2] < 6 for left, right in zip(heading, heading[1:])))
                box = pymupdf.Rect(heading[0][0], heading[0][1], heading[-1][2], heading[-1][3])
                for drawing in page.get_drawings():
                    if drawing["fill"] == (0.9529411792755127, 0.9607843160629272, 0.9686274528503418):
                        self.assertFalse(drawing["rect"].intersects(box), drawing["rect"])

    def test_index_lists_every_entry_in_order_with_printed_page_links(self):
        w.configure_layout(self.config)
        rows = [dict(self.records[0], id="later", headword="조판 견본", foreign="Layout sample", aliases=[]),
                dict(self.records[0], id="earlier", headword="가산 증가", foreign="Additive increase", aliases=[])]
        items = layout.build_items(rows, [], include_entry_ids=True)
        with pymupdf.open() as doc:
            for _ in range(3):
                doc.new_page(width=layout.PAGE_W, height=layout.PAGE_H)
            count = layout.append_index(doc, items, {"earlier": 2, "later": 3}, "ko", "색인", "-index")
            self.assertEqual(count, 2)
            page = doc[-1]
            text = re.sub(r"\s+", "", page.get_text())
            self.assertLess(text.index("가산증가"), text.index("조판견본"))
            self.assertIn("가산증가(Additiveincrease)", text)
            self.assertIn("조판견본(Layoutsample)", text)
            self.assertEqual({link["page"] for link in page.get_links()}, {1, 2})
            self.assertEqual({word[4] for word in page.get_text("words") if word[1] > 60} & {"1", "2"}, {"1", "2"})
            leaders = [drawing for drawing in page.get_drawings() if drawing["rect"].y0 > 70
                       and drawing["rect"].width > 10 and drawing["color"]
                       and all(abs(value - 0.45) < 0.001 for value in drawing["color"])]
            self.assertEqual(len(leaders), 2)
            dividers = [drawing for drawing in page.get_drawings() if drawing["rect"].width < 1
                        and drawing["rect"].height > 500]
            self.assertEqual(len(dividers), 2)
            self.assertTrue(all(layout.COLS[i].x1 < d["rect"].x0 < layout.COLS[i + 1].x0 for i, d in enumerate(dividers)))

    def test_publisher_logo_is_in_the_header_and_not_in_the_body(self):
        w.configure_layout(self.config)
        with pymupdf.open() as doc:
            page = doc.new_page(width=layout.PAGE_W, height=layout.PAGE_H)
            layout.draw_publisher_logo(page)
            self.assertGreaterEqual(len(page.get_xobjects()), 1)
            logo = page.get_pixmap(clip=pymupdf.Rect(650, 13, 666, 29), alpha=False)
            self.assertTrue(any(value < 255 for value in logo.samples))
            self.assertEqual(page.get_pixmap().pixel(300, 100), (255, 255, 255))

    def test_letter_bookmarks_point_to_individual_bands(self):
        w.configure_layout(self.config)
        rows = [dict(self.records[0], headword=head, aliases=[], id=str(i))
                for i, head in enumerate(["Alpha", "apple", "BFS", "Zip", "123"])]
        items = layout.build_items(rows, [], include_entry_ids=True)
        with tempfile.TemporaryDirectory() as temporary:
            report = {}
            pdf = layout.build_module("CS", items, temporary, report)
            with pymupdf.open(pdf) as doc:
                self.assertEqual(doc.get_toc()[1:], [[2, ch, i] for i, ch in enumerate("ABZ#", 1)])
                for page, ch in zip(doc, "ABZ#", strict=True):
                    self.assertEqual(page.get_text(clip=pymupdf.Rect(0, 40, 130, 98)).strip(), ch)
                self.assertEqual(report["CS"]["entry_pages"], dict(zip("01234", [1, 1, 2, 3, 4])))

    def test_real_layout_flows_across_columns_and_keeps_math_table_figure(self):
        w.configure_layout(self.config)
        paragraph = "경계 검사 문장은 세 단의 흐름과 다음 쪽의 연결을 확인하는 조판 자료이다. "
        rows = deepcopy(self.records)
        rows[0]["text"] += "\n\n" + "\n\n".join(f"{number} {paragraph * 3}" for number in range(120))
        rows[1]["text"] += "\n\n```python\ndef total(a):  # 합계\n\n    return sum(a)\n```"
        failed = []
        items = layout.build_items(rows, failed, include_entry_ids=True)
        self.assertEqual(failed, [])
        with tempfile.TemporaryDirectory() as temporary:
            report = {}
            for module in self.config["modules"]:
                group = [item for item in items if item["module"] == module["id"]]
                if not group:
                    continue
                pdf = layout.build_module(module["id"], group, temporary, report)
                self.assertEqual(report[module["id"]]["missing_glyphs"], "")
                with pymupdf.open(pdf) as document:
                    self.assertAlmostEqual(document[0].rect.width, 684.24, places=2)
                    self.assertAlmostEqual(document[0].rect.height, 885.48, places=2)
                    text = re.sub(r"\s+", "", "".join(page.get_text() for page in document))
                    if module["id"] == "CS":
                        self.assertGreater(document.page_count, 1)
                        self.assertIn("경계검사문장", text)
                        words = document[report["CS"]["entry_pages"][rows[0]["id"]] - 1].get_text("words")
                        for column in layout.COLS:
                            self.assertTrue(any(column.x0 <= word[0] < column.x1 and 50 < word[1] < 800
                                                for word in words))
                        formula_page = document[report["CS"]["entry_pages"][rows[1]["id"]] - 1]
                        self.assertIn("α≤β", text)
                        self.assertIn("x⋯y", text)
                        self.assertIn("기호", text)
                        self.assertIn("세상자를잇는", text)
                        self.assertGreater(len(formula_page.get_xobjects()), 0)
                        self.assertIn("deftotal(a):#합계returnsum(a)", text)
                        spans = {span["text"].strip(): (span["color"], span["font"])
                                 for block in formula_page.get_text("dict")["blocks"] for line in block.get("lines", [])
                                 for span in line["spans"]}
                        self.assertEqual(spans["def"][0], 0x0033B3)
                        self.assertIn("Mono", spans["def"][1])
                        self.assertEqual(spans["total"][0], 0x00627A)


if __name__ == "__main__":
    unittest.main()
