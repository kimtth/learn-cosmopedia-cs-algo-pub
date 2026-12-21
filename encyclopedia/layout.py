"""Reusable three-column encyclopedia layout, adapted from Cosmopedia.

Type settings come from `inspect_sources.py` (BRI page 200): body 7.7 pt on 8.2 pt leading, run-in bold sans
headwords, small-caps cross references (5.2 pt), running head with the page number and the first and last headword,
text colour #231f20. The page is 684.24 x 885.48 pt with three columns, 2 pt gutters, and 20 pt side margins.
The running head sits 24 pt from the top and the footer sits 17 pt from the bottom. Each headword starts after
a small gap, so an entry never touches the text of the previous one.

Use scripts\\encyclopedia.py, not this module directly. See docs\\reuse.md for provenance.
Set `preserve_paragraphs` to true on an entry to keep its edited paragraph boundaries during rendering.
Displayed headwords omit one full matching outer pair of 《》, 〈〉, 「」 or 『』. Source records and body punctuation stay unchanged.
"""
import colorsys
import hashlib
import json
import os
import re
import unicodedata
from functools import lru_cache
from html import escape, unescape
from html.parser import HTMLParser
from time import monotonic

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK_TITLE = "Specialist Encyclopedia"
MODULE_LABEL = {}


def module_label(module):
    return MODULE_LABEL.get(module, module)


# v31: make run-in prefix trimming transparent to highlight markers; v32: compact story joins
STYLE_VERSION = "v45-ko-reference-spacing"
PAGE_W, PAGE_H = 684.24, 885.48  # 241.4 x 312.4 mm, from the 20% page-reduction sample
MARGIN_X, GUTTER = 20, 2
COL_W = (PAGE_W - 2 * MARGIN_X - 2 * GUTTER) / 3
COLS = [pymupdf.Rect(MARGIN_X + i * (COL_W + GUTTER), 50, MARGIN_X + i * (COL_W + GUTTER) + COL_W, PAGE_H - 30) for i in range(3)]
HEAD_Y, RULE_Y, FOOT_Y = 24, 30, PAGE_H - 17
BAND_RULE_Y = COLS[0].y0 + 38 + 2
BAND_BOTTOM = BAND_RULE_Y + 0.8 + 6
MEDIABOX = pymupdf.Rect(0, 0, PAGE_W, PAGE_H)
INK = (0.137, 0.122, 0.125)  # #231f20
# A story of the whole module takes hours (the layout time grows with the square of the entries: 1,500 entries 19 s,
# 3,000 entries 127 s). So the module is laid out in stories of 1,500 entries. The next story starts below the text
# of the previous one, so no page stays half empty at a story end.
CHUNK_MAX = 1500
MIN_FLOW = 24  # points; a column with less room left is not used for the next story
HEADWORD_WIDTH_SAFETY = 10  # points; leave room for Story's body inset and font metric rounding
HEAD_SIZE = 9.2  # points; a headword is set larger than the 7.7 pt body so it stands apart from labels such as **예시**
HEAD_SCALE = HEAD_SIZE / 7.7  # _text_width measures at the body size
HIGHLIGHT = False  # set by --highlight-updates
FONT_DIR = os.path.join(ROOT, "fonts")
NOTO_DIR = FONT_DIR

# language -> (body regular, bold, italic, headword bold). CJK italic uses the regular font.
FONTS = {
    "en": ("LiberationSerif-Regular.ttf", "LiberationSerif-Bold.ttf", "LiberationSerif-Italic.ttf", "NotoSans-Bold.ttf"),
    "ja": ("NotoSerifJP-400.ttf", "NotoSerifJP-700.ttf", "NotoSerifJP-400.ttf", "NotoSansJP-700.ttf"),
    "ko": ("NotoSerifKR-400.ttf", "NotoSerifKR-700.ttf", "NotoSerifKR-400.ttf", "NotoSansKR-700.ttf"),
    "zh": ("NotoSerifJP-400.ttf",) * 4,
}
FALLBACK_FONTS = ("LiberationSans-Bold.ttf", "LiberationSerif-Regular.ttf", "LiberationSerif-Bold.ttf",
                  "LiberationSerif-Italic.ttf", "NotoSans-Regular.ttf", "NotoSansSymbols2-Regular.ttf",
                  "NotoSerifJP-400.ttf", "NotoSerifKR-400.ttf", "NotoSansKR-700.ttf", "NotoSansMath-Regular.ttf")
CODE_FONTS = ("NotoSansMono-Regular.ttf", "NotoSansMono-Bold.ttf")
# These source characters share outlines with another Unicode character in the installed fonts.
# Give each its own glyph ID, so a PDF ToUnicode map can preserve both characters without guessing.
DISTINCT_COPY_CHARS = "ʻə⁄／～・"


def font_path(name):
    p = os.path.join(NOTO_DIR, name)
    return p if os.path.exists(p) else os.path.join(FONT_DIR, name)


def font_asset(name):
    return "pdf-" + name.replace(".ttc", ".ttf")


def prepare_fonts(directory):
    """Cache source-font variants with distinct glyph IDs for ambiguous source characters."""
    import copy
    from fontTools.ttLib import TTFont

    os.makedirs(directory, exist_ok=True)
    names = set(FALLBACK_FONTS) | set(CODE_FONTS) | {name for family in FONTS.values() for name in family}
    for name in names:
        target = os.path.join(directory, font_asset(name))
        if os.path.exists(target):
            continue
        font = TTFont(font_path(name), fontNumber=0)
        cmap = font.getBestCmap()
        order = list(font.getGlyphOrder())
        for character in DISTINCT_COPY_CHARS:
            cp = ord(character)
            glyph = cmap.get(cp)
            if glyph is None or sum(value == glyph for value in cmap.values()) < 2:
                continue
            distinct = f"copyU{cp:06X}"
            font["glyf"][distinct] = copy.deepcopy(font["glyf"][glyph])
            for metrics in ("hmtx", "vmtx"):
                if metrics in font:
                    font[metrics].metrics[distinct] = font[metrics].metrics[glyph]
            order.append(distinct)
            for table in font["cmap"].tables:
                if table.isUnicode() and cp in table.cmap:
                    table.cmap[cp] = distinct
        font.setGlyphOrder(order)
        font.save(target)
        font.close()


@lru_cache(maxsize=None)
def _coverage_font(name):
    return pymupdf.Font(fontfile=font_path(name))


@lru_cache(maxsize=None)
def _font_for_character(name, character):
    if unicodedata.category(character) == "Sm" and _coverage_font("NotoSansMath-Regular.ttf").has_glyph(ord(character), fallback=False):
        return "NotoSansMath-Regular.ttf"
    if character.isspace() or _coverage_font(name).has_glyph(ord(character), fallback=False):
        return name
    candidates = FALLBACK_FONTS
    for fallback in candidates:
        if _coverage_font(fallback).has_glyph(ord(character), fallback=False):
            return fallback
    raise ValueError(f"No installed PDF font covers U+{ord(character):04X} {character!r} in {name}")


def font_runs(text, name):
    """Keep the original font wherever it has a glyph; group only required fallback runs."""
    runs = []
    for character in text:
        chosen = _font_for_character(name, character)
        if runs and runs[-1][0] == chosen:
            runs[-1][1] += character
        else:
            runs.append([chosen, character])
    return runs


@lru_cache(maxsize=None)
def _measure_font(name):
    return pymupdf.Font(fontfile=font_path(name))


@lru_cache(maxsize=8192)
def _text_width(text, lang):
    return sum(_measure_font(name).text_length(run, 7.7) for name, run in font_runs(text, FONTS[lang][3]))


def _headword_markup(head, lang):
    line_width = max(1, COL_W - HEADWORD_WIDTH_SAFETY)
    fits = _text_width(head, lang) * HEAD_SCALE <= line_width
    words = re.split(r"(\s+)", head)
    out = []
    for word in words:
        if word.isspace():
            out.append("&nbsp;" * len(word) if fits else escape(word))
            continue
        if not word or _text_width(word, lang) * HEAD_SCALE <= line_width:
            out.append(escape(word))
            continue
        if any(unicodedata.east_asian_width(char) in ("W", "F") for char in word):
            out.append(escape(word))
            continue
        clusters = []
        for char in word:
            if clusters and (unicodedata.combining(char) or char in "\ufe0e\ufe0f" or clusters[-1].endswith("\u200d")):
                clusters[-1] += char
            else:
                clusters.append(char)
        lines, line = [], ""
        for cluster in clusters:
            if line and _text_width(line + cluster, lang) * HEAD_SCALE > line_width:
                if len(line) > 1 and line[-1] == line[-2]:
                    # Keep repeated terminal letters off a forced break; MuPDF can map the pair as one glyph.
                    lines.append(line[:-1])
                    line = line[-1:] + cluster
                else:
                    lines.append(line)
                    line = cluster
            else:
                line += cluster
        if line:
            lines.append(line)
        out.append("<br>".join(escape(part) for part in lines))
    return "".join(out)


def font_fallbacks(html, lang):
    """Select explicit supported fonts for text nodes, without changing text or HTML attributes."""
    class FallbackHTML(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.result = []
            self.stack = [(None, FONTS[lang][0])]

        def handle_starttag(self, tag, attrs):
            self.result.append(self.get_starttag_text())
            attrs = dict(attrs)
            name = self.stack[-1][1]
            classes = (attrs.get("class") or "").split()
            if tag == "p":
                self.see = "s" in classes
            head_font = FONTS[lang][0] if getattr(self, "see", False) else FONTS[lang][3]  # cross-reference lines are set in the regular face
            families = {"hw": head_font, "sc": head_font, "rg": FONTS[lang][3],
                        "nja": FONTS["ja"][0], "nko": FONTS["ko"][0], "nzh": FONTS["zh"][0],
                        "xa": "NotoSerifKR-400.ttf", "xb": "NotoSerifJP-400.ttf", "mathbar": FONTS["en"][2],
                        "code": CODE_FONTS[0], "ck": CODE_FONTS[1]}
            name = next((families[c] for c in classes if c in families), name)
            if tag in ("b", "strong", "th") and name == FONTS[lang][0]:
                name = FONTS[lang][1]
            if tag in ("i", "em") and name == FONTS[lang][0]:
                name = FONTS[lang][2]
            if tag not in ("br", "hr", "img"):
                self.stack.append((tag, name))

        def handle_endtag(self, tag):
            self.result.append(f"</{tag}>")
            if self.stack[-1][0] == tag:
                self.stack.pop()

        def handle_data(self, data):
            name = self.stack[-1][1]
            for chosen, text in font_runs(data, name):
                text = escape(text)
                if chosen != name:
                    family = "fallback" + str(FALLBACK_FONTS.index(chosen))
                    text = f'<span style="font-family:{family};font-weight:normal;font-style:normal">{text}</span>'
                self.result.append(text)

    parser = FallbackHTML()
    parser.feed(html)
    parser.close()
    return "".join(parser.result)
MODULE_LANG = {}
# Source marks are optional; the independent workflow emits a separate source table.
SOURCE_MARKS = {}
# colour of the box of each source (white letter on it), shared by headword marks and the separate legend page
SOURCE_COLORS = {}
UPD_ON, UPD_OFF = "\ue000", "\ue001"  # sentinels around a newly added or updated span (audit highlight)


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def letter_color(lang, letter):
    """Colour of the page tab of a letter: every letter of the alphabet of the module (A-Z, kana rows, Korean initials) has its
    own colour. Hues follow the golden ratio so neighbouring letters differ strongly, are kept out of the pink range (hue 300-360
    degrees), and lightness alternates; `#` is grey. The colour depends on the letter only, so it is the same in every volume."""
    order = {"en": [chr(c) for c in range(65, 91)], "ja": [r[0] for r in JA_ROWS], "ko": list(HANGUL_INITIALS)}[lang]
    if letter not in order and "A" <= letter <= "Z":
        order = [chr(c) for c in range(65, 91)]
    if letter not in order:
        return (0.33, 0.33, 0.33)
    i = order.index(letter)
    return colorsys.hls_to_rgb(((i * 0.618034) % 1.0) * 0.8, 0.33 if i % 2 == 0 else 0.42, 0.7)
SEE = {"en": "See", "ja": "\u2192", "ko": "\u2192"}

JA_ROWS = ["あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの", "はひふへほ", "まみむめも", "やゆよ", "らりるれろ", "わをん"]
JA_SMALL = str.maketrans("ぁぃぅぇぉゃゅょゎっ", "あいうえおやゆよわつ")
HANGUL_INITIALS = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
IGNORED_TRANSLITERATION_MARKS = str.maketrans("", "", "ʿʾ")
# Letters that Unicode does not split into base letter + mark. Without this map Æthelred, Øresund, Łódź and Điện Biên Phủ got their own sections after Z
SORT_LETTERS = str.maketrans({"Æ": "AE", "æ": "ae", "Ø": "O", "ø": "o", "Ł": "L", "ł": "l", "Đ": "D", "đ": "d", "Ħ": "H", "ħ": "h",
                              "Œ": "OE", "œ": "oe", "Þ": "Th", "þ": "th", "Ð": "D", "ð": "d", "ß": "ss", "ı": "i"})
# Times New Roman and the fallback font have no glyph for these one-character unit signs, so the page showed an empty box
UNIT_SIGNS = str.maketrans({
    "㎈": "cal", "㎐": "Hz", "㎛": "μm", "㎜": "mm", "㎞": "km", "㎡": "m²", "㎦": "km³", "㏄": "cc",
    "㎢": "km²", "㎝": "cm", "㎾": "kW", "㎏": "kg", "㏊": "ha", "㎥": "m³", "㎑": "kHz",
    "㎎": "mg", "㎸": "kV", "㎒": "MHz", "㎉": "kcal", "㎖": "ml", "㎤": "cm³", "㎠": "cm²", "㎗": "dl",
})
# CJK compatibility ideographs (U+F900-U+FAFF, such as 金 or 李 used for a Korean reading) have no glyph in the fonts and printed as
# empty boxes. NFC maps each to the ordinary ideograph of the same shape. 631 of them were in the Korean module.
CJK_COMPAT = str.maketrans({chr(c): unicodedata.normalize("NFC", chr(c)) for c in range(0xF900, 0xFB00)
                            if unicodedata.normalize("NFC", chr(c)) != chr(c)})
# Rare ideographs that the Noto fonts lack: CJK Extension A (㷱, 㬀 in Korean names) and Extension B and later (𦇦 in 𦇦纈).
# They get Windows fonts that have them, so they do not print as empty boxes.
RARE_CJK = re.compile("([\u3400-\u4dbf]+)|([\U00020000-\U0003134f]+)")


def rare_cjk(html):
    return RARE_CJK.sub(lambda m: f'<span class="xa">{m.group(1)}</span>' if m.group(1) else f'<span class="xb">{m.group(2)}</span>', html)


def css(lang, prepared=False):
    reg, bold, ital, head = FONTS[lang]
    leading = 9.4 if lang == "ko" else 8.2
    reference_margin, reference_leading = (4, 9) if lang == "ko" else (3, 8.2)
    asset = font_asset if prepared else lambda name: name
    return f"""
@font-face {{ font-family: body; src: url({asset(reg)}); }}
@font-face {{ font-family: body; font-weight: bold; src: url({asset(bold)}); }}
@font-face {{ font-family: body; font-style: italic; src: url({asset(ital)}); }}
@font-face {{ font-family: head; font-weight: bold; src: url({asset(head)}); }}
@font-face {{ font-family: nja; src: url({asset(FONTS["ja"][0])}); }}
@font-face {{ font-family: nko; src: url({asset(FONTS["ko"][0])}); }}
@font-face {{ font-family: nzh; src: url({asset(FONTS["zh"][0])}); }}
@font-face {{ font-family: mathbar; src: url({asset(FONTS["en"][2])}); }}
@font-face {{ font-family: xa; src: url({asset("NotoSerifKR-400.ttf")}); }}
@font-face {{ font-family: xb; src: url({asset("NotoSerifJP-400.ttf")}); }}
@font-face {{ font-family: mono; src: url({asset(CODE_FONTS[0])}); }}
@font-face {{ font-family: mono; font-weight: bold; src: url({asset(CODE_FONTS[1])}); }}
{"".join(f"@font-face {{ font-family: fallback{i}; src: url({asset(name)}); }}" for i, name in enumerate(FALLBACK_FONTS))}
.nja {{ font-family: nja; }}
.nko {{ font-family: nko; }}
.nzh {{ font-family: nzh; }}
.mathbar {{ font-family: mathbar; }}
.xa {{ font-family: xa; }}
.xb {{ font-family: xb; }}
body {{ font-family: body; font-size: 7.7pt; line-height: {leading}pt; color: #231f20; text-align: justify; }}
p {{ margin: 0; padding: 0; }}
p.c {{ text-indent: 8pt; }}
p.e {{ margin-top: 12pt; }}
p.lb {{ margin-top: 7pt; text-indent: 0; }}
p.s {{ margin-top: {reference_margin}pt; line-height: {reference_leading}pt; }}
table.md {{ border-collapse: collapse; table-layout: fixed; width: 100%; margin: 7pt 0; font-size: 6.7pt; line-height: 7.2pt; text-align: left; }}
.md th, .md td {{ border: 0.35pt solid #777; padding: 1pt; vertical-align: top; }}
.md th {{ font-weight: bold; }}  /* no background: MuPDF paints a th background as a thin bar at every story break */
div.code {{ font-family: mono; font-size: 6.4pt; line-height: 7.6pt; text-align: left; color: #1f2328;
           margin: 8pt 0; }}
.code p {{ text-indent: 0; background-color: #f3f5f7; border-left: 1.2pt solid #8c959f; padding: 0 3pt; }}
.ck {{ font-weight: bold; color: #0033b3; }}
.cf {{ color: #00627a; }}
.cb {{ color: #871094; }}
.cs {{ color: #067d17; }}
.cn {{ color: #1750eb; }}
.cc {{ color: #6e7781; }}
.hw {{ font-family: head; font-weight: bold; font-size: {HEAD_SIZE}pt; }}
.rd {{ font-family: body; font-weight: normal; }}
.sc {{ font-family: head; font-weight: bold; font-size: 5.2pt; text-transform: uppercase; }}
p.s .hw {{ font-family: body; font-weight: normal; font-size: 7.7pt; }}
p.s .sc {{ font-family: body; font-weight: normal; font-size: 7.2pt; text-transform: none; }}
.rg {{ font-family: head; font-weight: bold; font-size: 5pt; color: #ffffff; background-color: #231f20; }}
{"".join(f".rg{m} {{ background-color: {c}; }}" for m, c in SOURCE_COLORS.items())}
.upd {{ background-color: #fff2a8; }}
"""


# ---------------------------------------------------------------- sorting and letters
def fold(s):
    s = s.translate(IGNORED_TRANSLITERATION_MARKS).translate(SORT_LETTERS)
    s = unicodedata.normalize("NFKD", s)
    s = unicodedata.normalize("NFC", "".join(c for c in s if not unicodedata.combining(c)))  # NFC recomposes the Hangul syllables that NFKD split into jamo
    # Quotes, spaces, symbols and the Hawaiian ʻokina (U+02BB, a "modifier letter") must not decide the order: ‘Oumuamua goes under O, ʻUlīʻulī under U
    s = "".join(c for c in s if unicodedata.category(c)[0] not in "PZS" and not "\u02b0" <= c <= "\u02ff")
    return re.sub(r"[^0-9A-Za-z\u00c0-\uffff]+", "", s).casefold()


def letter_of(lang, key):
    """Section letter: A-Z for English; kana row or Korean initial for the Japanese and Korean books, and A-Z for a Latin
    headword inside those books (`CASE`, `ADEOS`), so that it does not fall into `#`. `#` holds digits and symbols only."""
    key = (key or "").strip()
    if not key:
        return "#"
    c = key[0]
    if lang == "ja":
        c = unicodedata.normalize("NFKC", c)
        if "\u30a1" <= c <= "\u30f6":
            c = chr(ord(c) - 0x60)
        c = unicodedata.normalize("NFD", c)[0].translate(JA_SMALL)
        for row in JA_ROWS:
            if c in row:
                return row[0]
    if lang == "ko":
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3:
            return HANGUL_INITIALS[(o - 0xAC00) // 588]
    c = fold(c)
    return c[:1].upper() if c[:1].isascii() and c[:1].isalpha() else "#"


def letter_rank(lang, letter):
    """Order of the sections: the book's own script first, then Latin A-Z, then `#`."""
    if letter == "#":
        return 2
    return 1 if lang != "en" and "A" <= letter <= "Z" else 0


def ja_key(s):
    """Sort key of a Japanese entry: its kana reading, with katakana turned into hiragana."""
    return "".join(chr(ord(c) - 0x60) if "\u30a1" <= c <= "\u30f6" else c for c in fold(s))


# ---------------------------------------------------------------- input
def load_records(args):
    with open(args.input, encoding="utf-8") as source:
        return [row for line in source if line.strip() for row in [json.loads(line)]
                if not args.module or row["module"] == args.module]


def display_headword(headword):
    """Remove one full outer title-bracket pair, but keep interior and unmatched punctuation."""
    pairs = {"《": "》", "〈": "〉", "「": "」", "『": "』"}
    headword = headword.strip()
    if not headword or headword[0] not in pairs or headword[-1] != pairs[headword[0]]:
        return headword
    stack = []
    for i, character in enumerate(headword):
        if character in pairs:
            stack.append(pairs[character])
        elif character in pairs.values():
            if not stack or character != stack.pop():
                return headword
            if not stack and i != len(headword) - 1:
                return headword
    inner = headword[1:-1].strip()
    return inner if not stack and inner else headword


def build_items(recs, failed, *, include_entry_ids=False):
    """Entries plus 'See' stubs, sorted by module, letter and key."""
    items = []
    for r in recs:
        source_head = (r.get("headword") or "").strip().translate(CJK_COMPAT)
        head, text = display_headword(source_head), (r.get("text") or "").strip().translate(CJK_COMPAT)
        if not head or (not text and not r.get("heading_only")):
            failed.append({"concept_id": r.get("id"), "module": r.get("module"), "stage": "pdf",
                           "reason": "empty headword or text", "detail": head, "attempts": 1})
            continue
        lang = MODULE_LANG.get(r["module"], "en")
        lifespan = r.get("lifespan_label", "")
        items.append({"kind": "entry", "module": r["module"], "lang": lang, "head": head, "text": text,
                      "reading": (r.get("reading") or "").strip(), "foreign": (r.get("foreign") or "").strip(),
                      "marks": source_marks(r.get("sources")), "lifespan": lifespan,
                      "native": [{**n, "name": n["name"].translate(CJK_COMPAT)}
                                 for n in native_names_for_sources(r.get("native_names"), r.get("sources"))
                                 if n.get("name")] if lang == "en" else [],
                      "key": "\0".join(display_headword(part) for part in r["sort_key"].split("\0")) if r.get("sort_key")
                      else (ja_key(r.get("reading") or head) if lang == "ja" else fold(head)) or head})
        if include_entry_ids:
            items[-1]["entry_id"] = r["id"]
        if lang == "ko" and not re.search(r"[가-힣]", head):
            korean = [a.translate(CJK_COMPAT) for a in r.get("aliases") or () if re.search(r"[가-힣]", a)]
            if korean:
                items[-1]["ko_name"] = korean[0]
        if source_head != head:
            items[-1]["source_head"] = source_head
        if r.get("preserve_paragraphs") is True:
            items[-1]["preserve_paragraphs"] = True
        if HIGHLIGHT:
            items[-1]["upd"] = [u["new"] for u in r.get("updates") or [] if u.get("status") == "applied" and u.get("new")]
            spans = [u for u in r.get("updates") or [] if u.get("status") == "applied" and u.get("new")]
            if spans and all("start" in u and "end" in u for u in spans):
                items[-1]["upd_spans"] = spans
                items[-1]["update_source_text"] = r["text"]
        for field in ("aliases", "related_lookups"):
            for name in r.get(field) or ():
                a = display_headword(name.translate(CJK_COMPAT))
                if a and a != head:
                    item = {"kind": "see", "module": r["module"], "lang": lang, "head": a, "target": head,
                            "key": (ja_key(a) if lang == "ja" else fold(a)) or a}
                    if r.get("exact_lookup_target"):
                        item["exact_target"] = True
                    if field == "related_lookups":
                        item["related"] = True
                    items.append(item)
    for it in items:
        it["letter"] = letter_of(it["lang"], it["key"])
    # An alias line ("Aarhus See Århus") helps a reader find an entry by another name. When the alias is the headword of another entry
    # in the same module ("Washington See Washington, George" next to the state Washington), the line only confuses, so it is left out.
    heads = {(it["module"], it["head"].casefold()) for it in items if it["kind"] == "entry"}
    items = [it for it in items if it["kind"] != "see" or (it["module"], it["head"].casefold()) not in heads]
    # A lookup that differs from its target, or from another lookup of the same target, only in spacing
    # ("컴퓨터공학" next to "컴퓨터 공학", "Black Fly See Blackfly") adds a line without adding a name.
    spaced = lambda s: re.sub(r"\s+", "", s).casefold()
    seen = set()
    kept = []
    for it in items:
        if it["kind"] == "see":
            key = (it["module"], spaced(it["head"]), it["target"])
            if spaced(it["head"]) == spaced(it["target"]) or key in seen:
                continue
            seen.add(key)
        kept.append(it)
    items = kept
    items.sort(key=lambda x: (x["module"], letter_rank(x["lang"], x["letter"]), x["letter"], x["key"], x["kind"] != "entry"))
    return items


# ---------------------------------------------------------------- rendering of one part
MATH_SPAN = re.compile(r"\\{1,2}\((.*?)\\{1,2}\)|\\{1,2}\[(.*?)\\{1,2}\]", re.S)
SUPERSCRIPT_CHARS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ", "0123456789+−=()ni")
UNICODE_SUPERSCRIPT = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ]+")
BARE_EXPONENT = re.compile(r"\^(-?\d{1,3}(?:,\d{3})+|-?\d+|[A-Za-z]|\{[^}]*\})")


def _normalize_superscripts(text, html=False):
    def replacement(match):
        run = match.group()
        if all(character in "²³" for character in run):
            return run
        plain = run.translate(SUPERSCRIPT_CHARS)
        return "^{" + plain + "}" if html else plain

    return UNICODE_SUPERSCRIPT.sub(replacement, text)


MATH_SYMBOLS = {r"\pi": "π", r"\lambda": "λ", r"\infty": "∞", r"\to": "→", r"\leq": "≤", r"\ne": "≠", r"\circ": "∘",
                r"\ldots": "…", r"\sin": "sin", r"\cos": "cos", r"\Gamma": "Γ", r"\phi": "φ", r"\cdot": "·",
                r"\div": "÷", r"\log": "log", r"\ln": "ln", r"\alpha": "α", r"\partial": "∂", r"\omega": "ω",
                r"\cdots": "…", r"\times": "×", r"\Sigma": "Σ", r"\int": "∫", r"\mu": "μ", r"\varepsilon": "ε",
                r"\nu": "ν", r"\sigma": "σ", r"\tan": "tan", r"\geq": "≥", r"\Delta": "Δ", r"\simeq": "≃",
                r"\xi": "ξ"}


def math_text(src):
    """The LaTeX of one `\\( ... \\)` span as plain text; `^` and `_` still mark exponents and subscripts."""
    src = re.sub(r"\\\\(?=[A-Za-z{}])", lambda _: "\\", src)
    src = re.sub(r"\\operatorname\{([^}]*)\}", r"\1", src)
    src = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", src)
    src = re.sub(r"\\bar\{([^}]*)\}", lambda m: "".join(c + "\u0305" for c in m.group(1)), src)
    src = re.sub(r"\\[, ]", " ", src)
    src = re.sub(r"\\sqrt\{([^}]*)\}", r"√(\1)", src)
    src = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", lambda m: f"({m.group(1)})/({m.group(2)})", src)
    src = re.sub(r"\\[{}]", lambda m: m.group()[1], src)
    return re.sub(r"\\[A-Za-z]+", lambda m: MATH_SYMBOLS.get(m.group(), m.group()), src)


def math_html(src):
    """A LaTeX span as italic text with real superscripts and subscripts: `ax^2+bx+c=0`, `a_n`, `e^{-pt}`."""
    s = escape(math_text(src)).translate(UNIT_SIGNS)
    s = re.sub(r"(.\u0305)+", lambda m: f'<span class="mathbar">{m.group()}</span>', s)
    s = re.sub(r"\^(?:\{([^}]*)\}|(\S))", lambda m: f"<sup>{m.group(1) or m.group(2)}</sup>", s)
    s = re.sub(r"_(?:\{([^}]*)\}|(\S))", lambda m: f"<sub>{m.group(1) or m.group(2)}</sub>", s)
    return f"<i>{s}</i>"


CODE_FENCE = re.compile(r"(?ms)^```[ \t]*([\w+-]*)[ \t]*\n(.*?)\n```[ \t]*$")
CODE_MAX_COLS = 48  # characters per code line that fit one column at 6.4 pt
CODE_MARK = "\ue010"
CODE_TOKEN = re.compile(r"(?s)^.*?\ue010(\d+)\ue010.*$")
CODE_KEYWORDS = frozenset("and as assert break class continue def del elif else except False finally for from global if "
                          "import in is lambda None nonlocal not or pass raise return True try while with yield".split())
CODE_BUILTINS = frozenset("abs all any dict enumerate float int len list max min print range reversed set sorted str "
                          "sum tuple zip".split())
CODE_LEXEME = re.compile(r"(?P<cc>#.*$)|(?P<cs>'[^']*'|\"[^\"]*\")|(?P<cn>\b\d+(?:\.\d+)?\b)|(?P<w>[A-Za-z_]\w*)")


def code_html(source):
    """A fenced Python-style code block: monospace lines, indentation kept, keywords, names, strings, numbers and
    comments coloured. Pseudo code need not parse, so this is a small lexer, not the Python tokenizer."""
    out = []
    text_html = lambda s: escape(s).replace(" ", "&nbsp;")
    for line in source.expandtabs(4).split("\n"):
        parts, last, after_def = [], 0, False
        for m in CODE_LEXEME.finditer(line):
            parts.append(text_html(line[last:m.start()]))
            kind, text = m.lastgroup, m.group()
            if kind == "w":
                kind = ("ck" if text in CODE_KEYWORDS else "cf" if after_def else
                        "cb" if text in CODE_BUILTINS else None)
                after_def = text in ("def", "class")
            parts.append(f'<span class="{kind}">{text_html(text)}</span>' if kind else text_html(text))
            last = m.end()
        parts.append(text_html(line[last:]))
        out.append("<p>" + ("".join(parts) or "&nbsp;") + "</p>")
    return '<div class="code">' + "".join(out) + "</div>"


def printed_text(s):
    """The characters a body prints, with LaTeX spans turned into their plain text (for the missing-glyph check)."""
    codes = []
    s = CODE_FENCE.sub(lambda m: codes.append(m.group(2)) or "", s)
    s = FIGURE_LINE.sub(lambda m: m.group(1), s)
    lines, printable, i = s.splitlines(), [], 0
    while i < len(lines):
        header = _table_row(lines[i]) if i + 1 < len(lines) else None
        separator = _table_row(lines[i + 1]) if i + 1 < len(lines) else None
        if (header and separator and len(header) == len(separator) and len(header) >= 2
                and all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator)):
            rows = [header]
            i += 2
            while i < len(lines):
                row = _table_row(lines[i])
                if row is None:
                    break
                rows.append(row)
                i += 1
            printable.extend("\t".join(row) for row in rows)
        else:
            printable.append(lines[i])
            i += 1
    s = "\n".join(printable)
    text = _normalize_superscripts(
        MATH_SPAN.sub(lambda m: re.sub(r"[\^_{}]", "", math_text(m.group(1) if m.group(1) is not None else m.group(2))), s)
        .translate(UNIT_SIGNS))
    return BARE_EXPONENT.sub(lambda m: m[1].strip("{}"), text) + "".join("\n" + code for code in codes)


LITERAL_UNDERSCORE = "\ue003"  # `\_` in a text: an underscore that is not a subscript mark (Mendel's genotype A_B_)
URL = re.compile(r"(?:https?://|www\.)\S+")
SCRIPT_BASE = re.compile(r"[A-Za-z0-9\u0370-\u03ff\u1d00-\u1dbf\u2070-\u209f)\]⟩>*′|]")


def _closing(s, i):
    """Index just past the bracket that closes the `(` or `{` at s[i], or -1."""
    pair = {"(": ")", "{": "}"}[s[i]]
    depth = 0
    for j in range(i, len(s)):
        depth += (s[j] == s[i]) - (s[j] == pair)
        if depth == 0:
            return j + 1
    return -1


def _subscript_token(s, j, base):
    """End of the subscript that starts at s[j] after `_`: a Hangul word (V_잠긴), one Greek letter, a lowercase run
    (K_max, V_th), an uppercase or digit run (V_GS, F_A0); k_B is always one letter, as in k_BT."""
    for pattern in (r"[\uac00-\ud7a3]+", r"[\u0370-\u03ff]", r"[a-z]+", r"[A-Z0-9]+"):
        if m := re.compile(pattern).match(s, j):
            return j + 1 if base == "k" and s[j] == "B" else m.end()
    return -1


def _plain_scripts(s):
    """Plain-text math outside LaTeX spans: `^(…)` and `^γ` become superscripts, `_x`, `_(…)` and `_{…}` subscripts.
    Unicode has no subscript for most letters, so formulas write X_L, k_BT or e^(−z); URLs are left alone."""
    out, i, last = [], 0, 0
    urls = [m.span() for m in URL.finditer(s)]
    while i < len(s):
        c = s[i]
        if c in "^_" and i > 0 and SCRIPT_BASE.match(s[i - 1]) and not any(a <= i < b for a, b in urls):
            j, tag = i + 1, "sup" if c == "^" else "sub"
            end = _closing(s, j) if j < len(s) and s[j] in "({" else -1
            if end > 0:
                inner = s[j + 1:end - 1]
            elif c == "_":
                end = _subscript_token(s, j, s[i - 1]) if j < len(s) else -1
                inner = s[j:end]
            elif j < len(s) and not s[j].isspace() and s[j] not in "(),.;:!?<&":
                end, inner = j + 1, s[j]
            if end > 0:
                out.append(f"{s[last:i]}<{tag}>{_plain_scripts(inner)}</{tag}>")
                i = last = end
                continue
        i += 1
    out.append(s[last:])
    return "".join(out)


def plain_html(p):
    """Escape a text part; `**bold**` (a sub-heading inside a long entry) becomes <b>, `*italic*` becomes <i>, a title with
    asterisks in its name (`*M*A*S*H*`) stays whole, and a bare exponent (`10^-6`, `e^x`, `(1+1/n)^n`) or a plain-text
    script (`e^(−z)`, `k_B`) becomes a superscript or subscript."""
    p = _normalize_superscripts(p.replace("\\_", LITERAL_UNDERSCORE), html=True)
    s = re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", escape(p).translate(UNIT_SIGNS))
    # The HTML engine decodes the escaped text of a literal entity name (&lt; written as &amp;lt;) once too often,
    # so an entity such as &lt; or &#38; in the text is escaped one level further.
    s = re.sub(r"&amp;(#?\w+;)", r"&amp;amp;\1", s)
    s = re.sub(r"\*([A-Za-z](?:\*[A-Za-z])+)\*", lambda m: "<i>" + m.group(1).replace("*", "\ue002") + "</i>", s)
    s = re.sub(r"\*([^*\n]+)\*", r"<i>\1</i>", s).replace("\ue002", "*")
    s = BARE_EXPONENT.sub(lambda m: f"<sup>{m[1].strip('{}')}</sup>", s)
    return _plain_scripts(s).replace(LITERAL_UNDERSCORE, "_")


def inline(s):
    """Escape, then turn *italic* (scientific names, titles, foreign terms) into <i> and LaTeX spans into math markup."""
    parts = []
    start = 0
    for match in MATH_SPAN.finditer(s):
        parts.append(plain_html(s[start:match.start()]))
        parts.append(math_html(match.group(1) if match.group(1) is not None else match.group(2)))
        start = match.end()
    parts.append(plain_html(s[start:]))
    return "".join(parts)


# a topic particle right after the run-in headword (optionally after a parenthesis such as the Hanja): the headword and the
# description must read as one line, so the particle goes (최남선(崔남선)은 ... -> 최남선 (崔남선) ...)
TOPIC = re.compile(r"^\s*(\([^)]*\)|\uff08[^\uff09]*\uff09)?(?:(?:이란|란|은|는|이|가)(?=[\s,])|とは|は)")


def strip_topic(text):
    """Keep highlight markers from changing which topic particle is removed."""
    positions = [i for i, character in enumerate(text) if character not in (UPD_ON, UPD_OFF)]
    visible = "".join(text[i] for i in positions)
    match = TOPIC.match(visible)
    if not match:
        return text
    removed = set(positions[:match.end()])
    if match.group(1):
        removed.difference_update(positions[match.start(1):match.end(1)])
    return "".join(character for i, character in enumerate(text) if i not in removed)


def reading_html(it):
    """Kana after a Japanese headword, a pronunciation (IPA) after a foreign one, in parentheses."""
    r = it.get("reading")
    if not r:
        return ""
    if it["lang"] == "ja":
        return f'<span class="rd">（{escape(r)}）</span>'
    return f' <span class="rd">({escape(r)})</span>'


def foreign_html(it):
    """The original term of a Korean or Japanese headword, in parentheses after it."""
    f = it.get("foreign")
    if not f or f.casefold() == it.get("head", "").casefold():
        return ""
    # End an RTL name before the following life dates are resolved with it.
    boundary = "\u200e" if any(unicodedata.bidirectional(char) in {"R", "AL"} for char in f) else ""
    return f' <span class="rd">({escape(f)}){boundary}</span>'


def source_marks(sources):
    """Marks of the sources that hold the concept, in the fixed order of SOURCE_MARKS. A source is a code (`COL`), an id
    (`COL-3995`) or a dict with a `source` field."""
    codes = source_codes(sources)
    return "".join(dict.fromkeys(m for c, (m, _) in SOURCE_MARKS.items() if c in codes))


def source_codes(sources):
    return {(s.get("source") if isinstance(s, dict) else str(s)) for s in sources or []}


def native_names_for_sources(native_names, sources):
    return [name for name in native_names or [] if name.get("name")]


def native_names_for_item(item):
    marks = item.get("marks") or ""
    codes = [code for code, (mark, _) in SOURCE_MARKS.items() if mark in marks]
    return native_names_for_sources(item.get("native"), codes)


def marks_html(it):
    """After the headword (and reading): one small coloured box per source of the entry."""
    marks = "".join(dict.fromkeys((it.get("marks") or "").translate(str.maketrans("Yu", "UU"))))
    if not marks:
        return ""
    return " " + "&nbsp;".join(f'<span class="rg rg{m}">&nbsp;{m}&nbsp;</span>' for m in marks)


def mark_updates(par, upd):
    """Wrap each newly written span of `par` in sentinels (only the first occurrence of each)."""
    for u in upd or []:
        i = par.find(u)
        if i >= 0:
            par = par[:i] + UPD_ON + u + UPD_OFF + par[i + len(u):]
    return par


def inline_upd(s):
    return inline(s).replace(UPD_ON, '<span class="upd">').replace(UPD_OFF, "</span>")


def _table_row(line):
    """Split a Markdown table row, treating `\\|` as a literal pipe inside a cell."""
    line = line.strip()
    cells, cell, has_pipe = [], [], False
    i = 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cell.append("|")
            i += 2
        elif line[i] == "|":
            cells.append("".join(cell).strip())
            cell = []
            has_pipe = True
            i += 1
        else:
            cell.append(line[i])
            i += 1
    if not has_pipe:
        return None
    cells.append("".join(cell).strip())
    if line.startswith("|"):
        cells.pop(0)
    if line.endswith("|") and not line.endswith(r"\|"):
        cells.pop()
    return cells


def _column_widths(rows, columns, size):
    """Column widths in percent, from the text in the cells: a column whose longest cell fits on one line keeps
    that width; the remaining width goes to the columns that must wrap, in proportion to their text."""
    usable = COL_W - 12 - columns * 2.4  # the story inset and the cell padding and borders

    def width(text):
        text = re.sub(r"[*_`]", "", text)
        return _text_width(text, "ko") * size / 7.7 * 1.08 + 1 if text else 0  # table text is set a little wider

    natural = [max([width(row[i]) for row in rows if i < len(row)] + [4]) for i in range(columns)]
    # the narrowest a column can get: its longest run that cannot break (Hangul breaks between syllables)
    least = [max([width(w) for row in rows if i < len(row)
                  for w in re.findall(r"[^\s\uac00-\ud7a3·,;/]+[,;]?|[\uac00-\ud7a3]", row[i])] + [4])
             for i in range(columns)]
    if sum(natural) <= usable:
        spare = usable - sum(natural)  # every cell fits: longer columns take more of the spare width
        result = [n + spare * n / sum(natural) for n in natural]
    else:
        fixed, result = set(), [0.0] * columns
        while True:  # columns narrower than an equal share of the width left keep their natural width
            left = usable - sum(natural[i] for i in fixed)
            open_ = [i for i in range(columns) if i not in fixed]
            share = left / len(open_)
            small = [i for i in open_ if natural[i] <= share]
            if not small or len(small) == len(open_):
                break
            fixed.update(small)
        for i in fixed:
            result[i] = natural[i]
        total = sum(natural[i] for i in open_)
        for i in open_:
            result[i] = max(least[i], left * natural[i] / total)
        over = sum(result) - usable
        if over > 0:  # the least widths pushed the table too wide: take it from the wrapping columns that can give
            give = {i: result[i] - least[i] for i in open_ if result[i] > least[i]}
            for i, room in give.items():
                result[i] -= min(room, over * room / sum(give.values()))
    scale = 100 / sum(result)
    return [w * scale for w in result]


def _table_html(lines):
    header = _table_row(lines[0])
    separator = _table_row(lines[1])
    if not header or not separator or len(header) != len(separator) or len(header) < 2:
        return None
    if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator):
        return None

    alignments = ["center" if cell.startswith(":") and cell.endswith(":")
                  else "right" if cell.endswith(":") else "left" for cell in separator]
    rows = [_table_row(line) for line in lines[2:]]
    columns = max([len(header)] + [len(row) for row in rows if row])
    header += [""] * (columns - len(header))
    alignments += ["left"] * (columns - len(alignments))

    size = 5.2 if columns >= 7 else 6.2 if columns >= 5 else 6.7
    # MuPDF Story honours cell widths in points, not percentages, in a fixed-layout table
    widths = [w / 100 * (COL_W - 12 - columns * 2.4)
              for w in _column_widths([header] + [row for row in rows if row], columns, size)]

    def cells_html(cells, tag):
        cells += [""] * (columns - len(cells))
        return "<tr>" + "".join(
            f'<{tag} style="width:{widths[i]:.2f}pt;text-align:{alignments[i]}">{inline_upd(cell)}</{tag}>'
            for i, cell in enumerate(cells)
        ) + "</tr>"

    body = "".join(cells_html(row or [], "td") for row in rows)
    font_size = f"{size}pt"
    return f'<table class="md" style="font-size:{font_size}"><thead>{cells_html(header, "th")}</thead><tbody>{body}</tbody></table>'


FIGURES = os.path.join(ROOT, "figures")
# A line `![caption](figure:name)` in an article prints figures/name.svg (vector, text outlined) across the column width.
FIGURE_LINE = re.compile(r"^!\[([^\]\n]*)\]\(figure:([\w-]+)\)$", re.M)
FIGURE_W = COL_W - 12  # the story body inset
FIGURE_SLOT = re.compile(r"<!--fig:(\d+)-->")  # where a figure belongs in an article's HTML
TABLE_BLOCK = re.compile(r'(<table class="md".*?</table>)', re.S)
FIGURE_GAP = 8  # points above a figure and below its caption
SIDE_TAB_MAX = 18  # points; side tabs stay inside the 20 pt page margin
LABEL_START = re.compile(r"\*\*[^*]+\*\*")  # a paragraph that opens with a bold label, such as **예시**, starts a part of the entry


@lru_cache(maxsize=None)
def publisher_logo_pdf(path, color):
    with open(path, encoding="utf-8") as source:
        svg = source.read().replace("#000", color)
    with pymupdf.open(stream=svg.encode("utf-8"), filetype="svg") as image:
        return pymupdf.open("pdf", image.convert_to_pdf())


def draw_publisher_logo(page, color="#231f20", *, size=13, x=None, y=None):
    x = PAGE_W - MARGIN_X - size if x is None else x
    y = HEAD_Y - 10 if y is None else y
    path = os.path.join(FIGURES, "publisher-logo.svg")
    page.show_pdf_page(pymupdf.Rect(x, y, x + size, y + size), publisher_logo_pdf(path, color), 0)


def figure_pdf(name):
    """The SVG figure as a one-page vector PDF (show_pdf_page keeps vectors; the story would rasterize the SVG)."""
    with pymupdf.open(os.path.join(FIGURES, name + ".svg")) as svg:
        return pymupdf.open("pdf", svg.convert_to_pdf())


FIGURE_SLOTS = []  # (name, caption HTML, width, height) per slot number


def _figure_html(caption, name):
    """A slot marker: render_part places the figure there if it fits in the column, else at the top of the next
    column while the following text fills the rest of this one. The figure is never part of a text story."""
    with figure_pdf(name) as figure:
        width, height = figure[0].rect.width, figure[0].rect.height
    if width > FIGURE_W:  # the SVG gives the printed size; only shrink it to fit the column
        width, height = FIGURE_W, height * FIGURE_W / width
    note = (f'<p class="c" style="text-align: center; text-indent: 0; font-size: 6.4pt; margin: 1pt 0 0 0">'
            f'{inline(caption)}</p>' if caption else "")
    FIGURE_SLOTS.append((name, note, width, height))
    return f"<!--fig:{len(FIGURE_SLOTS) - 1}-->"


def _content_blocks(paragraph):
    """Keep Markdown tables separate from prose, including tables inside a paragraph."""
    lines = paragraph.splitlines()
    blocks, prose = [], []

    def flush_prose():
        if prose:
            text = "\n".join(prose).strip()
            if text:
                blocks.append(("text", text))
            prose.clear()

    i = 0
    while i < len(lines):
        if figure := FIGURE_LINE.fullmatch(lines[i].strip()):
            flush_prose()
            blocks.append(("table", _figure_html(figure.group(1), figure.group(2))))
            i += 1
            continue
        if i + 1 < len(lines):
            header = _table_row(lines[i])
            separator = _table_row(lines[i + 1])
            if (header and separator and len(header) == len(separator) and len(header) >= 2
                    and all(re.fullmatch(r":?-{3,}:?", cell) for cell in separator)):
                rows = [lines[i], lines[i + 1]]
                i += 2
                while i < len(lines) and _table_row(lines[i]) is not None:
                    rows.append(lines[i])
                    i += 1
                table = _table_html(rows)
                if table:
                    flush_prose()
                    blocks.append(("table", table))
                    continue
        prose.append(lines[i])
        i += 1
    flush_prose()
    return blocks


def _merge_prose_blocks(blocks, lang):
    merged, run = [], []
    for kind, content in blocks:
        if kind == "text":
            if LABEL_START.match(content.strip()) and run:  # a labelled part (**예시** ...) never joins the paragraph before it
                merged.extend(("text", part) for part in merge_short_paragraphs(run, lang))
                run.clear()
            run.append(content)
            continue
        if run:
            merged.extend(("text", part) for part in merge_short_paragraphs(run, lang))
            run.clear()
        merged.append((kind, content))  # a table or a code block stands alone
    if run:
        merged.extend(("text", part) for part in merge_short_paragraphs(run, lang))
    return merged


def native_html(it):
    """Print native-script names only when the matching source mark is present."""
    parts = []
    for n in native_names_for_item(it):
        rd = f' [<span class="nja">{escape(n["reading"])}</span>]' if n.get("reading") else ""
        parts.append(f'<span class="n{n["lang"]}">{_headword_markup(n["name"], n["lang"])}</span>{rd}')
    return f" ({'; '.join(parts)})" if parts else ""


SENTENCE_END = re.compile(r"(?<=[^\d][.!?])\s+|(?<=[。！？])|(?<=다\.)\s*")
MAX_MERGED_SENTENCES = 3


def merge_short_paragraphs(paras, lang):
    """Joins runs of one-sentence paragraphs, at most 3 sentences per paragraph, in an entry that is mostly such paragraphs.

    The rewrite sometimes puts every sentence in its own paragraph (8 paragraphs for 8 sentences). Other entries
    have 2 to 5 sentences per paragraph, so these look out of place. Only the paragraph breaks change.
    """
    single = [len([s for s in SENTENCE_END.split(p) if s.strip()]) == 1 for p in paras]
    if len(paras) < 3 or sum(single) * 3 < len(paras) * 2:
        return paras
    glue = "" if lang == "ja" else " "
    out, run = [], []
    for p, one in zip(paras, single):
        if one:
            run.append(p)
            if len(run) == MAX_MERGED_SENTENCES:
                out.append(glue.join(run))
                run = []
            continue
        if run:
            out.append(glue.join(run))
            run = []
        out.append(p)
    if run:
        out.append(glue.join(run))
    return out


def _first_body_word(it):
    text = it.get("update_source_text", it["text"]).translate(CJK_COMPAT)
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", text) if paragraph.strip()]
    if not paragraphs:
        return ""
    prefix = next((head for head in (it.get("source_head", it["head"]), it["head"])
                   if paragraphs[0].lower().startswith(head.lower())), None)
    body = paragraphs[0][len(prefix):] if prefix else paragraphs[0]
    if prefix and it["lang"] in ("ja", "ko"):
        body = strip_topic(body)
    body = body.lstrip(" ,、")
    # Japanese has no word spaces; probing the entire paragraph is both slow and too restrictive.
    match = re.match(r"\S{1,4}" if it["lang"] == "ja" else r"\S+", body)
    return match.group() if match else ""


def item_html(n, it):
    h = _headword_markup(it["head"], it["lang"])
    if it["kind"] == "see":
        note = " (관련 항목)" if it.get("related") and it["lang"] == "ko" else ""
        if edition := it.get("target_edition"):
            note += f' <span style="font-size: 6pt; white-space: nowrap">({escape(edition)})</span>'
        target, style = (it["target"], ' style="text-transform: none"') if it.get("exact_target") else (it["target"].upper(), "")
        punctuation = "" if it.get("exact_target") and not note and target.endswith(".") else "."
        return (f'<p id="h{n}" class="s"><span class="hw">{h}</span> {SEE[it["lang"]]} '
                f'<span class="sc"{style}>{escape(target)}</span>{note}{punctuation}</p>')
    text = it.get("update_source_text", it["text"])
    for span in reversed(it.get("upd_spans", [])):
        start, end = span["start"], span["end"]
        if text[start:end] != span["new"]:
            raise ValueError(f"Update span does not match: {it['head']}")
        replacement = re.sub(r"[^\n]+", lambda m: UPD_ON + m.group() + UPD_OFF, span["new"])
        text = text[:start] + replacement + text[end:]
    text = text.translate(CJK_COMPAT)
    codes = []

    def stash(match):
        codes.append(code_html(match.group(2)))
        return f"\n\n{CODE_MARK}{len(codes) - 1}{CODE_MARK}\n\n"
    text = CODE_FENCE.sub(stash, text)
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paras:
        return f'<p id="h{n}" class="e">{entry_heading(it, h)}</p>'
    positions = [i for i, character in enumerate(paras[0]) if character not in (UPD_ON, UPD_OFF)]
    visible = "".join(paras[0][i] for i in positions)
    prefix = None if it.get("keep_leading_headword") else next(
        (head for head in (it.get("source_head", it["head"]), it["head"])
         if visible.lower().startswith(head.lower())), None)
    if prefix:  # the headword is run in, so do not repeat it
        removed = set(positions[:len(prefix)])
        first = "".join(character for i, character in enumerate(paras[0]) if i not in removed)
        if it["lang"] in ("ja", "ko"):  # nothing may link the headword to the text: drop the topic particle (기전론은 -> 기전론 ...)
            first = strip_topic(first)
        positions = [i for i, character in enumerate(first) if character not in (UPD_ON, UPD_OFF)]
        visible = "".join(first[i] for i in positions)
        removed = set(positions[:len(visible) - len(visible.lstrip(" ,、"))])
        trimmed = "".join(character for i, character in enumerate(first) if i not in removed)
        paras[0] = trimmed if trimmed.replace(UPD_ON, "").replace(UPD_OFF, "") else paras[0]
    if not it.get("upd_spans"):
        paras = [mark_updates(p, it.get("upd")) for p in paras]
    blocks = [block for paragraph in paras for block in _content_blocks(paragraph)]
    blocks = [("table", codes[int(m.group(1))]) if kind == "text" and (m := CODE_TOKEN.fullmatch(content)) else (kind, content)
              for kind, content in blocks]
    if not it.get("preserve_paragraphs"):
        blocks = _merge_prose_blocks(blocks, it["lang"])
    first_kind, first = blocks.pop(0)
    head = entry_heading(it, h)
    if first_kind == "text":
        entry = f'<p id="h{n}" class="e">{head} {inline_upd(first)}</p>'
    else:
        entry = f'<p id="h{n}" class="e">{head}</p>{first}'
    out = [entry]
    out += [content if kind == "table" else
            f'<p class="lb">{inline_upd(content)}</p>' if LABEL_START.match(content.strip()) else
            f'<p class="c">{inline_upd(content)}</p>'
            for kind, content in blocks]
    return "".join(out)


def entry_heading(it, markup):
    head = f'<span class="hw">{markup}</span>{reading_html(it)}'
    marks, foreign = marks_html(it), foreign_html(it)
    label = it.get("lifespan")
    years = f'<span class="rd">{escape(label)}</span>' if label else ""
    if it.get("marks") == "w":
        return head + marks + foreign + native_html(it) + years
    return head + foreign + marks + native_html(it) + years


# ---------------------------------------------------------------- text layer (copy and search)
# MuPDF writes the ToUnicode map of a font (glyph -> character for copy and search) from the font's own cmap, with three faults:
# 1. A glyph that the cmap gives two code points gets the wrong one: Noto draws 輸 and the Kangxi radical ⾝ with one glyph,
#    so 輸 was copied as ⾝, 巽 as ⾈, 年 as the compatibility ideograph 年 (U+F98E), ㄱ as the half-width ﾡ.
# 2. A glyph that only a GSUB substitution reaches has no entry: Noto's `locl` digits in Latin text were copied as 堷堳堷.
# 3. A character outside the BMP is written as 5 hex digits, not as a UTF-16 surrogate pair: 𦇦 (U+261E6) was copied as ⚾.
# fix_text_layer rewrites every ToUnicode map from the embedded font. The drawn glyphs do not change.
AVOID_CP = ((0x2011, 0x2011), (0x22EF, 0x22EF), (0x2E80, 0x2FDF), (0xF900, 0xFAFF), (0xFE30, 0xFE4F), (0xFF00, 0xFFEF), (0x2F800, 0x2FA1F))
_GLYPH_TEXT = {}


def _cp_rank(cp, picked):
    # Extension B and later ideographs are drawn with MingLiU-ExtB (rare_cjk), so a Noto glyph stands for its BMP code point
    return (any(a <= cp <= b for a, b in AVOID_CP), cp > 0xFFFF, cp != picked, cp)


def _parse_tounicode(data):
    """gid -> text of a ToUnicode CMap as MuPDF writes it (bfchar and bfrange; a destination of 5 or 6 hex digits is one code point)."""
    def text(h):
        if len(h) <= 6:
            return chr(int(h, 16))
        return bytes.fromhex(h).decode("utf-16-be", "replace")
    out = {}
    for block in re.findall(r"beginbfchar(.*?)endbfchar", data, re.S):
        for src, dst in re.findall(r"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>", block):
            out[int(src, 16)] = text(dst)
    for block in re.findall(r"beginbfrange(.*?)endbfrange", data, re.S):
        for lo, hi, dst in re.findall(r"<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(<[0-9a-fA-F]+>|\[[^\]]*\])", block):
            lo, hi = int(lo, 16), int(hi, 16)
            if dst.startswith("["):
                for k, h in enumerate(re.findall(r"<([0-9a-fA-F]+)>", dst)):
                    out[lo + k] = text(h)
            else:
                base = text(dst[1:-1])
                for k in range(hi - lo + 1):
                    out[lo + k] = base[:-1] + chr(ord(base[-1]) + k)
    return out


def _font_glyph_text(data, name, picked):
    """gid -> text from the font itself: the preferred code point of each cmap glyph, then GSUB outputs that have none."""
    import io
    from fontTools.ttLib import TTCollection, TTFont
    from fontTools.agl import toUnicode
    if data[:4] == b"ttcf":
        fonts = TTCollection(io.BytesIO(data), lazy=True).fonts
        font = next((f for f in fonts if f["name"].getDebugName(4) == name or f["name"].getDebugName(6) == name.replace(" ", "")), fonts[0])
    else:
        font = TTFont(io.BytesIO(data), lazy=True)
    gid = {g: i for i, g in enumerate(font.getGlyphOrder())}
    cands = {}
    for table in font["cmap"].tables:
        if table.isUnicode():
            for cp, g in table.cmap.items():
                cands.setdefault(gid[g], set()).add(cp)
    out = {}
    for g, cps in cands.items():
        old = picked.get(g)
        best = min(cps, key=lambda cp: _cp_rank(cp, ord(old) if old and len(old) == 1 else None))
        out[g] = chr(best) if not 0xFB00 <= best <= 0xFB06 else unicodedata.normalize("NFKD", chr(best))  # ﬁ -> fi
        if 0xFB50 <= best <= 0xFDFF or 0xFE70 <= best <= 0xFEFF:
            out[g] = unicodedata.normalize("NFKC", chr(best))  # shaped Arabic glyphs copy as their source letters
        if 0xE000 <= best <= 0xF8FF:
            semantic = toUnicode(font.getGlyphOrder()[g])
            if semantic and not any(unicodedata.category(c) == "Co" for c in semantic):
                out[g] = unicodedata.normalize("NFKD", semantic)
    if "GSUB" in font and font["GSUB"].table.LookupList:
        gsub = font["GSUB"].table
        aalt = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "aalt" for i in fr.Feature.LookupListIndex}
        order = sorted(range(len(gsub.LookupList.Lookup)), key=lambda i: i in aalt)
        for _ in range(2):  # a second pass reaches glyphs that one substitution makes from another substituted glyph
            for i in order:
                lookup = gsub.LookupList.Lookup[i]
                for st in lookup.SubTable:
                    kind = lookup.LookupType
                    if kind == 7:
                        kind, st = st.ExtensionLookupType, st.ExtSubTable
                    if kind == 1:
                        pairs = [(a, [b]) for a, b in st.mapping.items()]
                    elif kind == 3:
                        pairs = list(st.alternates.items())
                    elif kind == 4:
                        for first, ligs in st.ligatures.items():
                            for lig in ligs:
                                parts = [out.get(gid.get(c)) for c in [first] + lig.Component]
                                target = gid.get(lig.LigGlyph)
                                if target is not None and target not in out and all(parts):
                                    out[target] = "".join(parts)
                        continue
                    else:
                        continue
                    for a, bs in pairs:
                        if gid.get(a) in out:
                            for b in bs:
                                if b in gid:
                                    out.setdefault(gid[b], out[gid[a]])
    return out


def _tounicode_cmap(mapping):
    lines = ["/CIDInit /ProcSet findresource begin", "12 dict begin", "begincmap",
             "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
             "/CMapName /Adobe-Identity-UCS def", "/CMapType 2 def",
             "1 begincodespacerange", "<0000> <FFFF>", "endcodespacerange"]
    entries = sorted((g, t) for g, t in mapping.items() if 0 <= g <= 0xFFFF and t)
    for k in range(0, len(entries), 100):
        chunk = entries[k:k + 100]
        lines.append(f"{len(chunk)} beginbfchar")
        lines += [f"<{g:04x}> <{t.encode('utf-16-be').hex()}>" for g, t in chunk]
        lines.append("endbfchar")
    lines += ["endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end"]
    return "\n".join(lines).encode("ascii")


def fix_text_layer(doc, *, font_xrefs=None):
    """Rewrite the ToUnicode map of every embedded Identity-H font so copied text equals the source text."""
    for xref in range(1, doc.xref_length()) if font_xrefs is None else font_xrefs:
        if doc.xref_get_key(xref, "Subtype") != ("name", "/Type0") or doc.xref_get_key(xref, "Encoding")[1] != "/Identity-H":
            continue
        kind, tu = doc.xref_get_key(xref, "ToUnicode")
        if kind != "xref":
            continue
        tu = int(tu.split()[0])
        desc = doc.xref_get_key(xref, "DescendantFonts")
        cid = int(re.search(r"(\d+) 0 R", desc[1]).group(1)) if desc[0] == "array" else int(desc[1].split()[0])
        fd = int(doc.xref_get_key(cid, "FontDescriptor")[1].split()[0])
        kind, ff = doc.xref_get_key(fd, "FontFile2")
        if kind != "xref":
            continue
        data = doc.xref_stream(int(ff.split()[0]))
        name = doc.xref_get_key(xref, "BaseFont")[1].lstrip("/").replace("#20", " ")
        name = re.sub(r"^[A-Z]{6}\+", "", name)
        picked = _parse_tounicode(doc.xref_stream(tu).decode("latin-1"))
        key = (name, len(data), hashlib.sha1(data[:65536] + data[-65536:]).hexdigest())
        if key not in _GLYPH_TEXT:
            _GLYPH_TEXT[key] = _font_glyph_text(data, name, picked)
        doc.update_stream(tu, _tounicode_cmap({**picked, **_GLYPH_TEXT[key]}))


def section_letter(letter):
    return letter.translate(str.maketrans("ㄲㄸㅃㅆㅉ", "ㄱㄷㅂㅅㅈ"))


def render_part(items, lang, path, *, compact_story_spacing=True, entry_gap=None):
    started = monotonic()
    module = items[0]["module"]
    print(f"{module}: preparing fonts", flush=True)
    font_dir = os.path.join(os.path.dirname(os.path.dirname(path)), "fonts")
    prepare_fonts(font_dir)
    archive = pymupdf.Archive(font_dir)
    story_css = css(lang, prepared=True)
    if entry_gap is not None:
        story_css += f"\np.e {{ margin-top: {entry_gap}pt; }}"
    story_gap = 5
    if compact_story_spacing:
        # Keep the published column inset; remove only excess vertical space at story joins.
        story_css += "\nbody { margin-bottom: 0; }"
        story_gap = 0
    first_on_page = {}
    figures = []  # (page number, box, figure name) of every placed figure
    pending = []  # figure slots that did not fit at the end of a column: drawn at the top of the next one
    in_table = False  # a table is being placed while figures are held
    writer = pymupdf.DocumentWriter(path)
    dev, page_num, rect_num, bottom = None, 0, -1, None  # rect_num: column in use; bottom: where its text ends

    def caption_height(note):
        if not note:
            return 0
        story = pymupdf.Story(html=font_fallbacks(rare_cjk("<body>" + note + "</body>"), lang),
                              user_css=story_css + "\nbody { margin: 0; }", archive=archive)
        _, filled = story.place(pymupdf.Rect(0, 0, COL_W, 400))
        return filled[3]

    def draw_figure(slot, col, y):
        """Draw figure `slot` from y down in column `col`; return where its caption ends."""
        name, note, width, height = FIGURE_SLOTS[slot]
        x0 = col.x0 + (col.width - width) / 2
        figures.append((page_num, pymupdf.Rect(x0, y, x0 + width, y + height), name))
        y += height
        if note:
            story = pymupdf.Story(html=font_fallbacks(rare_cjk("<body>" + note + "</body>"), lang),
                                  user_css=story_css + "\nbody { margin: 0; }", archive=archive)
            _, filled = story.place(pymupdf.Rect(col.x0, y, col.x1, col.y1))
            story.draw(dev)
            y = filled[3]
        return y + FIGURE_GAP

    section_page = 1

    def next_rect():
        """Start the next column; held figures go at its top, and the returned rect starts below them."""
        nonlocal dev, page_num, rect_num
        rect_num += 1
        if rect_num % 3 == 0:
            if dev:
                writer.end_page()
            dev = writer.begin_page(MEDIABOX)
            page_num += 1
        col = COLS[rect_num % 3]
        if page_num == section_page:
            col = pymupdf.Rect(col.x0, BAND_BOTTOM, col.x1, col.y1)
        y = col.y0
        while pending and not in_table:  # a table continues first; held figures follow it
            name, note, width, height = FIGURE_SLOTS[pending[0]]
            if y > col.y0 and y + height + caption_height(note) > col.y1:
                break  # the rest waits for the following column
            y = draw_figure(pending.pop(0), col, y)
        return col if y == col.y0 else pymupdf.Rect(col.x0, y + FIGURE_GAP, col.x1, col.y1)

    def place_figure(slot):
        nonlocal bottom
        name, note, width, height = FIGURE_SLOTS[slot]
        col = COLS[rect_num % 3] if rect_num >= 0 else None
        need = FIGURE_GAP + height + caption_height(note)
        if not pending and col is not None and bottom is not None and bottom + need <= col.y1:
            bottom = draw_figure(slot, col, bottom + FIGURE_GAP)
        else:
            pending.append(slot)  # the following text fills this column first

    def flush_pending():
        """Draw held figures right below the text that just ended, while they fit in its column."""
        nonlocal bottom
        col = COLS[rect_num % 3]
        while pending and bottom is not None:
            name, note, width, height = FIGURE_SLOTS[pending[0]]
            if bottom + FIGURE_GAP + height + caption_height(note) > col.y1:
                break
            bottom = draw_figure(pending.pop(0), col, bottom + FIGURE_GAP)

    def place_story(html, head_probe=None):
        nonlocal in_table
        parts = FIGURE_SLOT.split(html)  # text, slot, text, slot, ...
        for i, part in enumerate(parts):
            if i % 2:
                place_figure(int(part))
                continue
            blocks = TABLE_BLOCK.split(part) if pending else [part]  # prose, table, prose, ...
            for j, block in enumerate(blocks):
                if not block.strip():
                    continue
                in_table = j % 2 == 1 and bool(pending)
                place_text(block, head_probe if i == 0 and j == 0 else None)
                if in_table:
                    in_table = False
                    flush_pending()

    def place_text(html, head_probe=None):
        nonlocal bottom
        col = COLS[rect_num % 3] if rect_num >= 0 else None
        if col is not None and bottom is not None and col.y1 - bottom >= MIN_FLOW:
            rect = pymupdf.Rect(col.x0, bottom + story_gap, col.x1, col.y1)
            starts_below_column_top = rect.y0 > col.y0
        else:
            rect = next_rect()
            starts_below_column_top = False

        continuation_css = story_css + "\nbody { margin-top: 0; }" if compact_story_spacing else story_css
        active_css = continuation_css if starts_below_column_top else story_css
        if head_probe:
            probe_html = font_fallbacks(rare_cjk("<body>" + head_probe + "</body>"), lang)
            probe = pymupdf.Story(html=probe_html, user_css=active_css, archive=archive)
            more, _ = probe.place(rect)
            if more and starts_below_column_top:
                rect = next_rect()
                bottom = None
                active_css = story_css

        story = pymupdf.Story(
            html=font_fallbacks(rare_cjk("<body>" + html + "</body>"), lang),
            user_css=active_css, archive=archive)
        while True:
            more, filled = story.place(rect)

            def positionfn(pos):
                if pos.open_close & 1 and pos.id and pos.id.startswith("h"):
                    first_on_page.setdefault(page_num, []).append(int(pos.id[1:]))
            story.element_positions(positionfn)
            story.draw(dev)
            bottom = filled[3] if filled[3] > rect.y0 else None
            if not more:
                break
            rect = next_rect()
            bottom = None  # a full column: the next one starts at its top

    print(f"{module}: layout 0/{len(items)} items (0.0%)", flush=True)
    for s in range(0, len(items), CHUNK_MAX):
        html = []
        for k, it in enumerate(items[s:s + CHUNK_MAX]):
            n = s + k
            if n and section_letter(it["letter"]) != section_letter(items[n - 1]["letter"]):
                if html:
                    place_story("".join(html))
                    html = []
                while pending:
                    next_rect()
                rect_num += 2 - rect_num % 3
                bottom = None
                section_page = page_num + 1
            body_word = _first_body_word(it) if it["kind"] == "entry" else ""
            protects_head = (
                _text_width(it["head"], lang) * HEAD_SCALE + (_text_width(" " + body_word, lang) if body_word else 0)
            ) > COL_W - HEADWORD_WIDTH_SAFETY
            if protects_head:
                if html:
                    place_story("".join(html))
                    html = []
                entry_html = item_html(n, it)
                header = (item_html(n, it) if it["kind"] == "see" else
                          f'<p class="e">{entry_heading(it, _headword_markup(it["head"], lang))}'
                          f'{(" " + inline(body_word)) if body_word else ""}</p>')
                place_story(entry_html, header)
            else:
                html.append(item_html(n, it))
        if html:
            place_story("".join(html))
        completed = min(s + CHUNK_MAX, len(items))
        print(f"{module}: layout {completed}/{len(items)} items ({completed / len(items):.1%}); "
              f"{page_num} pages; elapsed {monotonic() - started:.1f}s", flush=True)
    while pending:  # figures held at the very end of the module
        next_rect()
    writer.end_page()
    writer.close()
    print(f"{module}: fixing text layer", flush=True)
    doc = pymupdf.open(path)
    fix_text_layer(doc)
    for number, box, name in figures:  # vector figures in the places the layout kept for them
        with figure_pdf(name) as figure:
            doc[number - 1].show_pdf_page(box, figure, 0)
    doc.saveIncr()
    n_pages = doc.page_count
    pages = []  # per page: first and last headword, and their letters; a page without an entry start continues the previous one
    for p in range(n_pages):
        ids = first_on_page.get(p + 1) or []
        if ids:
            a, b = items[ids[0]], items[ids[-1]]
            pages.append([a["head"], b["head"], a["letter"], b["letter"]])
        else:
            pages.append(list(pages[-1][1:2] * 2 + pages[-1][3:4] * 2) if pages else [items[0]["head"]] * 2 + [items[0]["letter"]] * 2)
    print(f"{module}: checking copied glyphs across {n_pages} pages", flush=True)
    text_layer = "".join(pg.get_text() for pg in doc)
    text_layer = re.sub("[\ufb00-\ufb06]", lambda m: unicodedata.normalize("NFKD", m.group()), text_layer)  # fi, ff ... ligatures
    seen = set(text_layer)
    for line in text_layer.splitlines():
        seen.update(unicodedata.normalize("NFC", line))  # the font maps ';' to U+037E; NFC folds it back
    want = set("".join(it["head"] + printed_text(it.get("text") or it.get("target", "")).replace("*", "")
                       + "".join(x["name"] + (x.get("reading") or "") for x in it.get("native") or []) for it in items)) - set(" \n\t\u00a0")
    if "\u00ad" in seen:
        seen.add("-")  # discretionary hyphens are extracted as soft hyphens
    missing = want - seen - {"\u2192"}
    if missing:
        # A run-in heading can consume the initial topic particle from the body.
        rendered = set(unescape(re.sub(r"<[^>]+>", "", "".join(item_html(n, it) for n, it in enumerate(items)))))
        missing.intersection_update(rendered)
    fonts = sorted({f[3] for pg in doc for f in pg.get_fonts()})
    doc.close()
    return {"pages": pages, "entry_pages": {str(n): p for p, ids in first_on_page.items() for n in ids},
            "missing_glyphs": "".join(sorted(missing)), "fonts": fonts}


with open(__file__, "rb") as _source:
    CODE_DIGEST = hashlib.sha1(_source.read()).hexdigest()[:12]  # any change to this engine re-lays every section
_FIGURE_DIGESTS = {}
USED_PARTS = set()  # section files the current build needs; the rest of the cache is stale


def _figure_digest(name):
    path = os.path.join(FIGURES, name + ".svg")
    if not os.path.isfile(path):
        return ""
    stat = os.stat(path)
    key = (path, stat.st_mtime_ns, stat.st_size)
    if key not in _FIGURE_DIGESTS:
        with open(path, "rb") as stream:
            _FIGURE_DIGESTS[key] = hashlib.sha1(stream.read()).hexdigest()
    return _FIGURE_DIGESTS[key]


def part_path(out, items, lang):
    """Cache file of one section, keyed by its items, the engine code, the figures it shows and the style flags."""
    rendered = [{**{k: v for k, v in item.items() if k != "ko_name"}, "native": native_names_for_item(item)} for item in items]
    blob = json.dumps(rendered, sort_keys=True, ensure_ascii=False)
    figures = {name: _figure_digest(name) for name in sorted(set(re.findall(r"figure:([\w-]+)", blob)))}
    extra = json.dumps([CODE_DIGEST, figures, HIGHLIGHT, repr(SOURCE_MARKS), repr(SOURCE_COLORS)], sort_keys=True)
    h = hashlib.sha1((STYLE_VERSION + extra + blob).encode("utf-8")).hexdigest()[:12]
    path = os.path.join(out, "parts", f"{items[0]['module']}_{items[0]['letter']}-{items[-1]['letter']}_{h}.pdf")
    USED_PARTS.add(os.path.normcase(os.path.abspath(path)))
    return path


def prune_cache(out):
    """Remove section files no part of the last build used, and the merged module copies. Returns the count."""
    removed = 0
    parts = os.path.join(out, "parts")
    if os.path.isdir(parts):
        for name in os.listdir(parts):
            path = os.path.join(parts, name)
            base = path[:-5] + ".pdf" if name.endswith(".json") else path
            if os.path.normcase(os.path.abspath(base)) not in USED_PARTS:
                os.remove(path)
                removed += 1
    for name in os.listdir(out) if os.path.isdir(out) else []:
        if name.startswith("module_") and name.endswith(".pdf"):
            os.remove(os.path.join(out, name))
            removed += 1
    return removed


# ---------------------------------------------------------------- module assembly
def draw_footer(page, font, module):
    """Book and module name only; source explanations belong on the separate legend page."""
    size = 6.2
    head = f"{BOOK_TITLE} \u00b7 {module_label(module)}"
    lang = MODULE_LANG[module]
    runs = font_runs(head, FONTS[lang][3])
    width = sum(_measure_font(name).text_length(text, size) for name, text in runs)
    x = (PAGE_W - width) / 2
    for index, (name, text) in enumerate(runs):
        key = f"footer{index}"
        page.insert_font(fontname=key, fontfile=font_path(name))
        page.insert_text((x, FOOT_Y), text, fontname=key, fontsize=size, color=INK)
        x += _measure_font(name).text_length(text, size)


def append_index(doc, items, entry_pages, lang, title, module):
    """Append every entry in order, with printed page numbers and links to the article pages."""
    MODULE_LABEL[module], MODULE_LANG[module] = title, lang
    font = _measure_font(FONTS[lang][0])
    rows = {}
    count = 0
    for item in items:
        if item["kind"] != "entry":
            continue
        key = item["entry_id"]
        if key not in entry_pages:
            raise ValueError(f"Index entry has no article page: {key}")
        count += 1
        name = item["head"]
        if name not in rows:
            rows[name] = {"item": item, "pages": []}
        if entry_pages[key] not in rows[name]["pages"]:
            rows[name]["pages"].append(entry_pages[key])
    ordered = sorted(rows.values(), key=lambda row: (letter_rank(lang, row["item"]["letter"]),
                                                     row["item"]["letter"], row["item"]["key"]))
    size, leading = 7.7, 13 if lang == "ko" else 11
    PAD = 6  # keeps page numbers clear of the divider between index columns
    top, bottom = 78, PAGE_H - 36
    page, column, y = None, -1, top
    registered = {}

    def width(text):
        return sum(_measure_font(name).text_length(run, size) for name, run in font_runs(text, FONTS[lang][0]))

    def write(page, text, x, baseline):
        for name, run in font_runs(text, FONTS[lang][0]):
            if name not in registered:
                registered[name] = f"index{len(registered)}"
                page.insert_font(fontname=registered[name], fontfile=font_path(name))
            page.insert_text((x, baseline), run, fontname=registered[name], fontsize=size, color=INK)
            x += _measure_font(name).text_length(run, size)
        return x

    def new_page():
        nonlocal page, column, y, registered
        page = doc.new_page(width=PAGE_W, height=PAGE_H)
        registered = {}
        column, y = 0, top
        page.insert_font(fontname="index-title", fontfile=font_path(FONTS[lang][0]))
        page.insert_text((COLS[0].x0, 61), title, fontname="index-title", fontsize=18, color=INK)
        page.draw_line((COLS[0].x0, RULE_Y), (COLS[-1].x1, RULE_Y), color=INK, width=0.4)
        for left, right in zip(COLS, COLS[1:]):
            divider = (left.x1 + right.x0) / 2
            page.draw_line((divider, top - 8), (divider, bottom + 2), color=(0.55, 0.55, 0.55), width=0.4)
        number = str(page.number)  # the unnumbered cover is PDF page 1
        if page.number % 2:
            x = COLS[-1].x1 - 21 - font.text_length(number, 6.9)
        else:
            x = COLS[0].x0
        page.insert_text((x, HEAD_Y), number, fontname="index-title", fontsize=6.9, color=INK)
        draw_publisher_logo(page)
        draw_footer(page, font, module)

    def next_column():
        nonlocal column, y
        column += 1
        if column == len(COLS):
            new_page()
        y = top

    def wrap(text, available):
        lines, current = [], ""
        for char in text:
            if width(current + char) <= available:
                current += char
                continue
            if not current:
                lines.append(char)
                continue
            split = current.rfind(" ")
            if split > 0:
                lines.append(current[:split])
                current = current[split + 1:] + char
            else:
                lines.append(current)
                current = char
        if current:
            lines.append(current)
        return lines

    new_page()
    for row in ordered:
        label = row["item"]["head"]
        foreign = row["item"].get("foreign", "")
        if lang == "ko" and foreign and foreign.casefold() != label.casefold():
            label += f" ({foreign})"
        elif lang == "ko" and row["item"].get("ko_name"):
            label += f" ({row['item']['ko_name']})"
        targets = sorted(row["pages"])
        numbers = ", ".join(str(target - 1) for target in targets)
        available = COL_W - 2 * PAD - width(numbers) - 12
        lines = wrap(label, available)
        for index, line in enumerate(lines):
            if y + leading > bottom:
                next_column()
            col = COLS[column]
            x = col.x0 + (PAD if column else 0)
            right_edge = col.x1 - (PAD if column < len(COLS) - 1 else 0)
            end = write(page, line, x, y)
            if index == len(lines) - 1:
                right = right_edge - width(numbers)
                if right - end > 6:
                    page.draw_line((end + 3, y - 2), (right - 3, y - 2), color=(0.45, 0.45, 0.45),
                                   width=0.35)
                write(page, numbers, right, y)
                rect = pymupdf.Rect(x, y - size, right_edge, y + 3)
                for target in targets:
                    page.insert_link({"kind": pymupdf.LINK_GOTO, "page": target - 1, "from": rect})
            y += leading
    return count


def stamp(doc, meta, module, lang, letters, font_dir=None, *, page_offset=0):
    """Running heads, page numbers, letter tab and footer."""
    head_file = os.path.join(font_dir, font_asset(FONTS[lang][3])) if font_dir else font_path(FONTS[lang][3])
    font = pymupdf.Font(fontfile=head_file)
    run_fonts = {}

    def running_text(page, text, x, size, draw=True):
        width = 0
        for name, run in font_runs(text, FONTS[lang][3]):
            if name not in run_fonts:
                path = os.path.join(font_dir, font_asset(name)) if font_dir else font_path(name)
                run_fonts[name] = (pymupdf.Font(fontfile=path), path, "rh" + str(len(run_fonts)))
            selected, path, key = run_fonts[name]
            if draw:
                page.insert_font(fontname=key, fontfile=path)
                page.insert_text((x + width, HEAD_Y), run, fontname=key, fontsize=size, color=INK)
            width += selected.text_length(run, size)
        return width
    for i, page in enumerate(doc):
        page.insert_font(fontname="hd", fontfile=head_file)
        num = str(page_offset + i + 1)
        m = meta[i]
        if m.get("initial"):
            initial = m["initial"]
            color = letter_color(lang, initial)
            page.insert_text((COLS[0].x0, BAND_RULE_Y - 8), initial, fontname="hd", fontsize=34, color=color)
            page.draw_line((COLS[0].x0, BAND_RULE_Y), (COLS[-1].x1, BAND_RULE_Y), color=color, width=0.8)
        if lang == "en":  # the running-head font has no CJK glyphs; drop the native-script gloss of a headword
            m = {**m, **{k: re.sub(r"\s*\([^)]*[^\x00-\x7f][^)]*\)", "", m[k]) for k in ("first", "last")}}
        span = f"{m['first']}  \u2013  {m['last']}" if m["first"] != m["last"] else m["first"]
        right = ((page_offset + i) % 2 == 0)  # page 1 is a right-hand page
        size = 6.9
        if right:
            x = COLS[-1].x1 - 21 - font.text_length(num, size)
            page.insert_text((x, HEAD_Y), num, fontname="hd", fontsize=size, color=INK)
            running_text(page, span, x - 8 - running_text(page, span, 0, size, draw=False), size)
        else:
            page.insert_text((COLS[0].x0, HEAD_Y), num, fontname="hd", fontsize=size, color=INK)
            running_text(page, span, COLS[0].x0 + font.text_length(num, size) + 8, size)
        page.draw_line((COLS[0].x0, RULE_Y), (COLS[-1].x1, RULE_Y), color=INK, width=0.4)
        draw_publisher_logo(page)
        draw_footer(page, font, module)
        tab = m["letter"] if m["letter"] == m["last_letter"] else f"{m['letter']}\u2013{m['last_letter']}"
        index_letters = m.get("index_letters", letters)
        frac = index_letters.index(m["letter"]) / max(1, len(index_letters))  # thumb index: tab slides down the edge
        y = 70 + frac * (PAGE_H - 200)
        w = font.text_length(tab, 7) + 8
        if w > SIDE_TAB_MAX:  # a long label would run into the text columns: set it upright along the edge
            h = w
            w = SIDE_TAB_MAX
            r = pymupdf.Rect(PAGE_W - w, y, PAGE_W, y + h) if right else pymupdf.Rect(0, y, w, y + h)
            page.draw_rect(r, color=None, fill=letter_color(lang, m["letter"]))
            page.insert_text((r.x0 + w / 2 + 2.5, r.y1 - 4), tab, fontname="hd", fontsize=7, color=(1, 1, 1), rotate=90)
            continue
        r = pymupdf.Rect(PAGE_W - w, y, PAGE_W, y + 16) if right else pymupdf.Rect(0, y, w, y + 16)
        page.draw_rect(r, color=None, fill=letter_color(lang, m["letter"]))
        page.insert_text((r.x0 + 4, y + 11), tab, fontname="hd", fontsize=7, color=(1, 1, 1))


LAYOUT_STATE = ("BOOK_TITLE", "MODULE_LABEL", "MODULE_LANG", "FONT_DIR", "NOTO_DIR", "FIGURES", "HIGHLIGHT",
                "SOURCE_MARKS", "SOURCE_COLORS")


def _render_section(state, part, lang, path):
    """Worker: lay out one letter section into its own cached PDF. A spawned process starts without the
    configuration, so the parent's layout settings are applied first."""
    globals().update(state)
    FIGURE_SLOTS.clear()
    info = render_part(part, lang, path)
    with open(path[:-4] + ".json.tmp", "w", encoding="utf-8") as stream:
        json.dump(info, stream, ensure_ascii=False)
    os.replace(path[:-4] + ".json.tmp", path[:-4] + ".json")
    return info


def module_sections(items):
    """Split a module into its letter sections (a tense initial joins its plain one: ㄲ goes with ㄱ)."""
    sections = []
    for index, item in enumerate(items):
        if not sections or section_letter(item["letter"]) != section_letter(items[index - 1]["letter"]):
            sections.append((index, []))
        sections[-1][1].append(item)
    return sections


def prelayout(jobs_by_module, out, *, workers=None):
    """Lay out the missing sections of every module in one shared process pool.

    `jobs_by_module` maps a module name to (items, lang). The sections are written as the cached part files
    that `build_module` reuses, so the later per-module pass only merges and stamps.
    """
    os.makedirs(os.path.join(out, "parts"), exist_ok=True)
    font_dir = os.path.join(out, "fonts")
    prepare_fonts(font_dir)
    jobs = []
    for module, (items, lang) in jobs_by_module.items():
        for start, section in module_sections(items):
            part = [{**item, "native": native_names_for_item(item)} for item in section]
            path = part_path(out, part, lang)
            if not (os.path.exists(path) and os.path.exists(path[:-4] + ".json")):
                jobs.append((module, part, lang, path))
    if not jobs:
        return 0
    state = {name: globals()[name] for name in LAYOUT_STATE}
    workers = min(len(jobs), workers or os.cpu_count() or 1)
    print(f"prelayout: {len(jobs)} sections of {len(jobs_by_module)} modules with {workers} processes", flush=True)
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_render_section, state, part, lang, path): (module, path)
                   for module, part, lang, path in jobs}
        for done, future in enumerate(as_completed(futures), 1):
            future.result()
            if done % 10 == 0 or done == len(jobs):
                print(f"prelayout: {done}/{len(jobs)} sections", flush=True)
    return len(jobs)


def build_module(module, items, out, report, *, workers=None, page_offset=0):
    """Lay out each letter section as its own part, in parallel, then merge the parts into one module PDF.
    Parts are cached by content, so a change re-lays only its section. Merging stores each identical font
    program once: saving with garbage collection level 4 joins duplicate objects."""
    lang = items[0]["lang"]
    os.makedirs(os.path.join(out, "parts"), exist_ok=True)
    font_dir = os.path.join(out, "fonts")
    prepare_fonts(font_dir)  # once here, so parallel sections never write the same font file
    letters = list(dict.fromkeys(it["letter"] for it in items))
    sections = []
    for start, section in module_sections(items):
        part = [{**item, "native": native_names_for_item(item)} for item in section]
        sections.append((start, part, part_path(out, part, lang)))
    infos, jobs = {}, []
    for start, part, path in sections:
        side = path[:-4] + ".json"
        if os.path.exists(path) and os.path.exists(side):
            with open(side, encoding="utf-8") as stream:
                infos[path] = json.load(stream)
        else:
            jobs.append((part, path))
    reused = len(sections) - len(jobs)
    if reused:
        print(f"{module}: reusing {reused} cached section layouts", flush=True)
    state = {name: globals()[name] for name in LAYOUT_STATE}
    workers = min(len(jobs), workers or os.cpu_count() or 1)
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        print(f"{module}: laying out {len(jobs)} sections with {workers} processes", flush=True)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {path: pool.submit(_render_section, state, part, lang, path) for part, path in jobs}
            infos.update({path: future.result() for path, future in futures.items()})
    else:
        for part, path in jobs:
            infos[path] = _render_section(state, part, lang, path)
    merged = pymupdf.open()
    meta, toc, entry_pages = [], {}, {}
    fonts, missing = set(), set()
    for start, part, path in sections:
        info = infos[path]
        offset = merged.page_count
        with pymupdf.open(path) as sub:
            merged.insert_pdf(sub)
        fonts.update(info["fonts"])
        missing.update(info["missing_glyphs"])
        entry_pages.update({str(start + int(n)): offset + page for n, page in info["entry_pages"].items()})
        for k, pg in enumerate(info["pages"]):
            meta.append({"first": pg[0], "last": pg[1], "letter": pg[2], "last_letter": pg[3]})
            initial = section_letter(pg[2])
            if initial not in toc:
                meta[-1]["initial"] = initial
                toc[initial] = offset + k + 1
    print(f"{module}: stamping {merged.page_count} pages", flush=True)
    stamp(merged, meta, module, lang, letters, font_dir=font_dir, page_offset=page_offset)
    print(f"{module}: fixing stamped text layer", flush=True)
    fix_text_layer(merged)  # also the running-head font that stamp adds
    merged.set_toc([[1, module_label(module), 1]] + [[2, t, p] for t, p in toc.items()])
    pdf = os.path.join(out, f"module_{module}{'_highlight' if HIGHLIGHT else ''}.pdf")
    print(f"{module}: saving {merged.page_count} pages", flush=True)
    merged.save(pdf, garbage=4, deflate=True)
    report[module] = {"entries": sum(1 for i in items if i["kind"] == "entry"),
                      "see_stubs": sum(1 for i in items if i["kind"] == "see"),
                      "pages": merged.page_count, "parts_rendered": len(jobs), "parts_reused": reused,
                      "fonts": sorted(fonts), "missing_glyphs": "".join(sorted(missing)), "file": pdf}
    if any("entry_id" in item for item in items):
        entry_pages = {item["entry_id"]: entry_pages[str(index)]
                       for index, item in enumerate(items) if item["kind"] == "entry"}
        if len(entry_pages) != report[module]["entries"]:
            raise ValueError(f"Missing or duplicate article page locations: {module}")
        report[module]["entry_pages"] = entry_pages
    merged.close()
    print(f"{module}: complete; {report[module]['entries']} entries; {report[module]['pages']} pages", flush=True)
    return pdf


def require_full_render_review(input_path, review_path):
    with open(review_path, encoding="utf-8") as source:
        review = json.load(source)
    if (review.get("schema_version") != 1 or review.get("ready_for_full_render") is not True
            or review.get("pending_checks") != []):
        raise ValueError("Full PDF rendering is blocked: finish all content reviews and corrections first.")
    expected = review.get("input_sha256")
    if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
        raise ValueError("Full PDF rendering requires the reviewed input SHA-256.")
    with open(input_path, "rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != expected:
        raise ValueError("PDF input differs from the reviewed final input.")


