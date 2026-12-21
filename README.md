# Specialist Encyclopedia Project

This project produces a Korean and English encyclopedia of software algorithms and computer science terms, typeset as three-column PDFs.

## Overview

- **Two editions:** The Korean and English editions contain the same material and are produced as separate PDFs.
- **Scope:** The first edition has 1,273 headwords: 286 foundational terms, 647 added after reassessing their importance, 8 field overviews, 106 additions from references, and 226 terms from a software architect's glossary. The list and selection criteria are in the [editorial plan](docs/editorial-plan.md).
- **Writing principles:** Entries are written for readers with the intellectual understanding of a 12-year-old. Each entry includes background, principles, differences from other methods, advantages and disadvantages, an analogy, illustrated step-by-step examples, and short pseudocode.
- **Sources:** Wikipedia dumps are consulted in English, Japanese, then Korean; external sources supplement facts not found there. See the [editorial rules](docs/editorial-rules.md).
- **Publication:** Only entries reviewed and approved by a person are included in the public edition. See the [publication process](docs/publishing.md).

| Writing category | Contents | Headwords |
|---|---|--:|
| Computer Science (`CS`, `CS-EN`) | Computer science terms, field overviews, additions from references, and a software architect's glossary<br>Korean and English | 996 |
| Algorithms (`ALGO`, `ALGO-EN`) | Algorithms and data structures, with step-by-step illustrations<br>Korean and English | 277 |
| **Total** | Both editions contain the same headwords (2,546 entries across the two editions) | **1,273** |

These categories are writing units only. `scripts\batch.py merge` merges `ALGO` into `CS`, so the PDFs use a single alphabetical order for each language.

The headword counts are based on the first-edition plan. Writing progress is tracked in the `첫판 작업` sheet of the [headword spreadsheet](docs/headwords/headword-candidates.xlsx).

## Getting started

Requirements: Python 3.13 or later, [uv](https://docs.astral.sh/uv/), and 7-Zip. `uv.lock` is not committed, so create it with `uv lock` in a fresh clone. Packages come from PyPI by default; to use a mirror, set `UV_DEFAULT_INDEX` (see the [development guide](docs/development.md)).

```powershell
$env:PYTHONUTF8='1'
uv lock
uv run --locked python scripts\encyclopedia.py restore
uv sync --locked
.\scripts\build.ps1 validate
.\scripts\build.ps1 render
```

See the [development guide](docs/development.md) for the file structure, package mirror, writing workflow, and reuse instructions. Agent rules are in [AGENTS.md](AGENTS.md); the [Korean original](docs/AGENTS.ko.md) is also available.

