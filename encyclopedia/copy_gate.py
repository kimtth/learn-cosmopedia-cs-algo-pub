"""Copy gate for the public (dist) edition: how close an article may be to one proprietary source.

No law or standards body sets a similarity percentage. The gate follows two common points:
- Names, titles, numbers and short phrases are not protected (37 CFR 202.1), so they do not count.
- Editors read a similarity report closely above about 15-20% overall, and concentrated overlap with one
  source is the strongest sign of copying. The gate uses the low end, 15%, per source.

An article fails when, against any one source in the same language:
- more than 15% of its shingles (5 words in English, 8 characters in Japanese and Korean) also occur in
  that source, ignoring shingles that are at least half names or numbers; or
- it shares a stretch of more than 8 words (English) or 18 characters (Japanese, Korean), not counting
  names and numbers inside the stretch.
"""
import difflib
import re

SHARE_LIMIT = 0.15
RUN_LIMIT = {False: 8, True: 18}
SHINGLE = {False: 5, True: 8}
MASK = "#"


def tokens(text, cjk):
    text = re.sub(r"\[img:[^\]]*\]", " ", text)
    if cjk:
        return [MASK if c.isdigit() else c for c in text if not c.isspace()]
    return [MASK if w[0].isupper() or w[0].isdigit() else w.lower() for w in re.findall(r"\w+", text)]


def shingles(toks, n):
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)
            if sum(t == MASK for t in toks[i:i + n]) * 2 < n}


def check(text, sources, cjk):
    """Return {"share", "run", "runs", "fail"} for `text` against each source separately."""
    n = SHINGLE[cjk]
    body = tokens(text, cjk)
    grams = shingles(body, n)
    share = run = 0
    runs = []
    for source in sources:
        src = tokens(source, cjk)
        shared = grams & shingles(src, n)
        share = max(share, len(shared) / max(1, len(grams)))
        if not shared:
            continue
        for block in difflib.SequenceMatcher(None, body, src, autojunk=False).get_matching_blocks():
            seg = body[block.a:block.a + block.size]
            size = sum(t != MASK for t in seg)
            run = max(run, size)
            if size > RUN_LIMIT[cjk] // 2:
                runs.append(("" if cjk else " ").join(seg))
    return {"share": round(share, 4), "run": run, "runs": sorted(set(runs), key=len, reverse=True)[:8],
            "fail": share > SHARE_LIMIT or run > RUN_LIMIT[cjk]}
