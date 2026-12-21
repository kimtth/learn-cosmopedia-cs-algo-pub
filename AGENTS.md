# Specialist Encyclopedia Production Guidelines

Before starting work, read `README.md`, `docs\development.md`, `encyclopedia.toml`, and `docs\editorial-rules.md`. Read relevant skills in `.github\skills`.

## 1. Scope

- Proceed in this order: select the scope → confirm the scope → decide on an approach → research → incorporate the draft.
- Do not decide the audience, difficulty, number of entries, or excluded fields without the user. The CS and ALGO modules derived from the folder name are editable initial settings.
- `tests\examples` contains typesetting fixtures. Do not approve or move them as actual encyclopedia entries. Tests and `--sample` rendering use them, so do not delete them.
- Do not fill gaps with unverified assumptions. Keep unreviewed entries as drafts and exclude them from the publication edition.
- Do not put work progress, internal judgments, costs, or model names in reader-facing PDFs. Include only approved text and sources.

## 2. Research and Writing

Follow the source access order and rules for verifying that sources concern the same subject in `docs\editorial-rules.md`.

- Check Wikipedia in this order: English dump → Wikimedia Enterprise API (latest English revision) → Japanese dump → Korean dump. When English and Korean Wikipedia disagree, follow English Wikipedia. Read ZIM files in `KIWIX_DIR` (default: `kiwix`) with `uv run --locked --with libzim python scripts\wiki.py <en|ja|ko> "<headword>"`; if the title is not found, search the text with `--search`. Use the Korean dump to check Korean headwords and terminology, and use it as factual evidence only as a last resort among all sources. Do not start with a web search. Search external sources only for facts not verified through the four stages.
- Produce English and Korean editions together: research → write in English → translate into Korean → compare the editions. Both editions must contain the same information. Follow the English and Korean editions section of `docs\editorial-rules.md`. The Korean edition must read as if originally written in Korean, not as a literal translation; correct awkward English as well. See the style section of the same document.
- Write headwords naming fields as overview entries and use tables to organize subfields, key concepts, and related entries. Follow the field overview section of `docs\editorial-rules.md`.
- When dividing writing among multiple agents, a fast model may draft batches for speed. The user decides whether each fast-model batch receives a separate review; record any batch for which review is omitted in the work log. When reviewing, follow the fast-model drafts section of `.github\skills\encyclopedia-authoring\SKILL.md`. In all cases, a person must review the material before publication approval.
- Record the location of each paragraph's factual evidence (source and section number) in the editorial records. Automated checks do not replace fact-checking.
- Distinguish headwords, aliases, original-language names, and mathematical symbols. Do not merge entries merely because their names match.
- Distinguish an algorithm's applicability conditions, definition of input size, computational model, and worst-case, average-case, and amortized complexity. Do not claim improvements that have not been proved.
- Do not reuse source sentences by translating them or substituting synonyms. Check the terms of use for each source.

## 3. Data and Typesetting

- The canonical entries are `data\entries.jsonl`; the source list is `data\sources.jsonl`. Follow `docs\data-format.md`.
- Change subjects, languages, modules, and paths in `encyclopedia.toml`. Do not add paths from the original repository.
- The existing three-column typesetting is in `encyclopedia\layout.py`. Do not change sizes or margins arbitrarily.
- Follow `docs\layout.md` for when Korean jamo or alphabet sections start on a new page and use header bands. Distinguish these from index tabs at the top or side of each page, and do not report unimplemented rules as supported features.
- Use only the bundled OFL fonts in public PDFs. Do not silently substitute installed Windows fonts.
- When changing equations, tables, or figures, inspect the actual PDF and extracted text for the affected document.
- The current typesetter does not support complex LaTeX. Do not claim it does; use an outlined SVG or explanatory text instead.
- Write pseudocode in ` ```python ` code blocks, with at most 48 characters per line. Do not convert it to a table. See `docs\layout.md` for supported features.
- Show step-by-step algorithm examples as SVG figures, not tables. Tables require readers to compare cell text and do not clearly show changes between steps. Draw the array or graph state in the same position at each step, using colors and borders to distinguish pivots, comparison targets, and finalized cells. Do not merely list results: use arrows to show transitions such as movement, comparisons, swaps, or visit order, and state the criterion applied at each step (for example, pivot 5). Use multiple figures for an entry if one becomes too complex. Draw with `scripts\figures.py` and convert text to outlines using the bundled fonts. Use sources such as hello-algo and VisuAlgo only for inspiration on presentation; do not copy their figures. Use tables for non-sequential comparisons, such as properties or complexity.

## 4. Approval and Publication

1. Validate drafts with `uv run --locked python scripts\encyclopedia.py validate`.
2. Create PDFs with `uv run --locked python scripts\encyclopedia.py render`. Separate Korean and English editions appear in `release` (`<file_prefix>_Korean_Edition_pub.pdf`, `<file_prefix>_English_Edition_pub.pdf`). Review both. `--sample` outputs go to `out\sample`.
3. Review sentence-level evidence, notation, equations, source rights, overlapping wording, and actual page layout. Set `review_status="approved"` only for approved entries.
4. Set `book.text_license` to match the actual materials. Do not describe the text as Wikipedia-based if Wikipedia was not used.
5. Use `prepare-review` to create an unapproved review form. The designated reviewer approves it only after completing all checks. Agents must not invent user approval or fill approval fields automatically.
6. Run `render --publish` only when the hashes of approved inputs, code, fonts, and figures match.
7. Once all language editions of the actual manuscript have PDFs, source lists, and reports, `post-update-clean` runs automatically once. Follow `.github\skills\post-update-clean\SKILL.md`: retain files needed for rerendering and later work, and remove unnecessary review outputs and temporary copies only after checking the public edition. Document the last render and changes.
8. Commit fonts, licenses, SVGs, canonical entries, and sources (`data\*.jsonl`) only as archives in `7z`. Extract them first in a new working environment. Evidence logs, Wikipedia extracts, and review images under `sources\private` are shared in `7z\evidence.7z` so other contributors can maintain variants and later editions. Do not commit copyrighted reference books (`sources\private\reference`), same-language comparison texts (`comparisons.jsonl`), environment files, keys, approval records, or review outputs.

`--sample` cannot be used for publication. If the review form is missing or outdated, do not bypass it; review again. Creating a publication edition does not mean uploading or distributing it externally.

## 5. Implementation and Verification

- Identify the cause and change only what is needed. Add dependencies only when clearly necessary.
- Tests: `uv run --locked python -m unittest discover -s tests -v`.
- Run relevant tests after changes. Do not claim to have inspected a PDF when only code was checked.
- Set `$env:PYTHONUTF8='1'` when running Python in PowerShell. Read and write files as UTF-8.
- Do not revert existing user changes or delete files belonging to other work.
- Keep responses and reader-facing prose short and clear, following `.github\skills\clarity-efficiency\SKILL.md`.

---

# Entry Writing Principles

Keep each explanation concise but sufficient for understanding. Write from the perspective of a reader with the intellectual understanding of a 12-year-old, rather than merely asking whether a 12-year-old can read the words. Avoid verbosity, but briefly add explanations needed for understanding.

Examples must be concrete and described step by step, not just symbols and words, without losing the essence. Write pseudocode in Python style, simply and intuitively.

Explain the problem being solved, how the method differs from other common methods in the same category, and its advantages and disadvantages. Use an analogy to build intuition. Problems arise from the need to solve or improve something; definitions and symbols alone omit that background and make the explanation harder to understand.

Do not prioritize brevity or abstract academic completeness at the expense of concrete examples. Make the content understandable to a reader with the intellectual understanding of a 12-year-old without losing the essence.

Do not omit example steps using symbols: make the changes concrete and visually distinct. Show algorithm steps in SVG figures rather than tables, which make changes harder to perceive. Merely listing results is not enough; use arrows or other means to show what moved where and what was compared. If one figure would be too complex (for example, division and merging, or a graph and distance table), use multiple figures for one entry.

Pseudocode example:

```python
def transformer_with_adapter(x):
  residual = x
  x = SelfAttention(x)
  x = FFN(x) # adapter
  x = LN(x + residual)
  residual = x
  x = FFN(x) # transformer FFN
  x = FFN(x) # adapter
  x = LN(x + residual)
  return x
```
