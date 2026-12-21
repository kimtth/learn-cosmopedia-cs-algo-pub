"""Draw article figures as SVG with outlined text from the bundled fonts.

Usage: uv run --locked python scripts\\figures.py [name ...]
"""

from __future__ import annotations

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
FIGURES = ROOT / "figures"

INK = "#231f20"
PIVOT, SMALL, BIG, FIXED = "#f5a54a", "#8cc0ea", "#95d5a4", "#c9ced6"
WAIT = "#9a9a9a"


class Outliner:
    """Turns a string into one SVG path in points, measured with the font's own advances."""

    def __init__(self, *files: str):
        self.fonts = [TTFont(FONTS / name) for name in files]

    def _font(self, char: str) -> TTFont:
        for font in self.fonts:
            if ord(char) in font.getBestCmap():
                return font
        raise SystemExit(f"no bundled glyph for {char!r}")

    def width(self, text: str, size: float) -> float:
        total = 0.0
        for char in text:
            font = self._font(char)
            name = font.getBestCmap()[ord(char)]
            total += font["hmtx"][name][0] * size / font["head"].unitsPerEm
        return total

    def path(self, text: str, size: float, x: float, y: float, anchor: str = "start", fill: str = INK) -> str:
        if anchor == "middle":
            x -= self.width(text, size) / 2
        parts = []
        for char in text:
            font = self._font(char)
            name = font.getBestCmap()[ord(char)]
            scale = size / font["head"].unitsPerEm
            glyphs = font.getGlyphSet()
            pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
            glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            parts.append(pen.getCommands())
            x += font["hmtx"][name][0] * scale
        return f'<path fill="{fill}" d="{"".join(parts)}"/>'


def arrow(x1: float, y1: float, x2: float, y2: float, color: str) -> str:
    """A straight line from (x1, y1) with a filled head touching (x2, y2)."""
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / length, dy / length
    bx, by = x2 - 3.2 * ux, y2 - 3.2 * uy
    head = f"{x2:.2f},{y2:.2f} {bx - 1.7 * uy:.2f},{by + 1.7 * ux:.2f} {bx + 1.7 * uy:.2f},{by - 1.7 * ux:.2f}"
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{bx:.2f}" y2="{by:.2f}" stroke="{color}" stroke-width="0.9"/>'
            f'<polygon points="{head}" fill="{color}"/>')


def quicksort() -> str:
    """Each row is the list before one partition. Arrows show where each value of the partitioned group lands."""
    digits = Outliner("NotoSans-Bold.ttf")
    words = Outliner("NotoSansKR-700.ttf", "NotoSans-Bold.ttf")
    p, s, b, w, f = "pivot", "small", "big", "wait", "fixed"
    rows = [
        ("1단계", "피벗 5", [(5, p), (3, s), (8, b), (1, s), (9, b), (2, s)]),
        ("2단계", "피벗 3", [(3, p), (1, s), (2, s), (5, f), (8, w), (9, w)]),
        ("3단계", "피벗 1", [(1, p), (2, b), (3, f), (5, f), (8, w), (9, w)]),
        ("4단계", "피벗 8", [(1, f), (2, f), (3, f), (5, f), (8, p), (9, b)]),
        ("끝", "", [(1, f), (2, f), (3, f), (5, f), (8, f), (9, f)]),
    ]
    fills = {p: PIVOT, s: SMALL, b: BIG, f: FIXED, w: "#ffffff"}
    lines = {p: "#c96a12", s: "#2f7fc4", b: "#2e9150"}
    legend = [(p, "피벗"), (s, "작은 값"), (b, "큰 값"), (f, "자리 확정"), (w, "대기")]

    width, label_w, cell, gap, row_gap = 200, 34, 22, 4, 20
    top = 16
    height = top + len(rows) * (cell + row_gap) - row_gap + 1
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">']

    x = 1.0
    for kind, text in legend:
        stroke = WAIT if kind == w else INK
        out.append(f'<rect x="{x:.2f}" y="2" width="7" height="7" fill="{fills[kind]}" '
                   f'stroke="{stroke}" stroke-width="0.6"/>')
        out.append(words.path(text, 6.5, x + 9, 8.3))
        x += 9 + words.width(text, 6.5) + 6

    def left(c: int) -> float:
        return label_w + c * (cell + gap)

    for r, (label, note, cells) in enumerate(rows):
        y = top + r * (cell + row_gap)
        out.append(words.path(label, 7, 1, y + (8.5 if note else cell / 2 + 2.5)))
        if note:
            out.append(words.path(note, 6, 1, y + 17.5, fill=lines[p]))
        for c, (value, kind) in enumerate(cells):
            ink = WAIT if kind == w else INK
            thick = 1.4 if kind == p else 0.7
            out.append(f'<rect x="{left(c)}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fills[kind]}" '
                       f'stroke="{WAIT if kind == w else INK}" stroke-width="{thick}"/>')
            out.append(digits.path(str(value), 9, left(c) + cell / 2, y + cell / 2 + 3.2, "middle", ink))
        if r + 1 < len(rows):
            after = [value for value, _ in rows[r + 1][2]]
            y1, y2 = y + cell + 1.5, y + cell + row_gap - 1.5
            for c, (value, kind) in enumerate(cells):
                if kind in lines:
                    to = after.index(value)
                    out.append(arrow(left(c) + cell / 2, y1, left(to) + cell / 2, y2, lines[kind]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


ORANGE, BLUE, GREEN = "#c96a12", "#2f7fc4", "#2e9150"
_WORDS: list[Outliner] = []


def words() -> Outliner:
    if not _WORDS:
        _WORDS.append(Outliner("NotoSansKR-700.ttf", "NotoSans-Bold.ttf"))
    return _WORDS[0]


def svg(width: float, height: float, body: list[str]) -> str:
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">')
    return "\n".join([head, *body, "</svg>"]) + "\n"


def box(x: float, y: float, w: float, h: float, fill: str = "#ffffff", stroke: str = INK,
        width: float = 0.7, rx: float = 2) -> str:
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')


def text(s: str, size: float, x: float, y: float, anchor: str = "start", fill: str = INK) -> str:
    return words().path(s, size, x, y, anchor, fill)


def centered(s: str, size: float, x: float, y: float, w: float, h: float, fill: str = INK) -> str:
    """Text centred in a box; y is nudged so that Korean and digits sit on the middle."""
    return text(s, size, x + w / 2, y + h / 2 + size * 0.36, "middle", fill)


def edge_arrow(a: tuple[float, float], b: tuple[float, float], r: float, color: str) -> str:
    """An arrow between two circle centres, trimmed to the circle edges."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = (dx * dx + dy * dy) ** 0.5
    return arrow(a[0] + dx * r / d, a[1] + dy * r / d, b[0] - dx * (r + 0.6) / d, b[1] - dy * (r + 0.6) / d, color)


def tree(nodes: dict[int, tuple[float, float]], edges: list[tuple[int, int]], fills: dict[int, str],
         r: float = 6.5, path: list[int] | None = None) -> list[str]:
    out = []
    on_path = set(zip(path or [], (path or [])[1:]))
    for a, b in edges:
        if (a, b) in on_path:
            out.append(edge_arrow(nodes[a], nodes[b], r, ORANGE))
        else:
            (x1, y1), (x2, y2) = nodes[a], nodes[b]
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="0.7"/>')
    for key, (x, y) in nodes.items():
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fills.get(key, "#ffffff")}" '
                   f'stroke="{INK}" stroke-width="0.7"/>')
        out.append(text(str(key), 7.5, x, y + 2.7, "middle"))
    return out


def angular_binding() -> str:
    """A counter: data flows to the screen through [ ], a click flows back through ( )."""
    out = [text("데이터(컴포넌트)", 6.5, 58, 8, "middle"), text("화면(템플릿)", 6.5, 170, 8, "middle")]
    rows = [("1 처음", "count = 0", None, "0", None, "data"),
            ("2 클릭", "count = 1", SMALL, "0", "pressed", "event"),
            ("3 갱신", "count = 1", None, "1", PIVOT, "data")]
    for i, (label, data, data_fill, shown, screen_mark, flow) in enumerate(rows):
        y = 14 + i * 34
        out.append(text(label, 6.5, 1, y + 14))
        out.append(box(30, y, 56, 22, data_fill or "#ffffff"))
        out.append(centered(data, 6.5, 30, y, 56, 22))
        out.append(box(142, y, 56, 22))
        pressed = screen_mark == "pressed"
        out.append(box(147, y + 5, 18, 12, SMALL if pressed else FIXED, width=1.2 if pressed else 0.6))
        out.append(centered("+1", 6, 147, y + 5, 18, 12))
        out.append(box(172, y + 5, 20, 12, PIVOT if screen_mark == PIVOT else "#ffffff", width=0.6))
        out.append(centered(shown, 7, 172, y + 5, 20, 12))
        if flow == "data":
            out.append(arrow(88, y + 11, 140, y + 11, ORANGE))
            out.append(text("[ ] 속성 바인딩", 5.5, 114, y + 7.5, "middle", ORANGE))
        else:
            out.append(arrow(146, y + 11, 88, y + 11, BLUE))
            out.append(text("( ) 이벤트 바인딩", 5.5, 117, y + 7.5, "middle", BLUE))
            out.append(text("add() 실행", 5.5, 117, y + 19.5, "middle", BLUE))
    return svg(200, 14 + 3 * 34 - 10, out)


def kafka_partitions() -> str:
    """One topic, two partitions; a key always goes to the same partition, and each consumer keeps its own offset."""
    out = [text("토픽: 주문", 7, 50, 8)]
    cell_w, cell_h, x0 = 32, 18, 50

    def row(y: float, label: str, cells: list[str], fill: str) -> None:
        out.append(text(label, 6, x0, y - 3))
        for k, s in enumerate(cells):
            x = x0 + k * (cell_w + 3)
            out.append(box(x, y, cell_w, cell_h, fill))
            out.append(text(str(k), 5, x + 2, y + 6, fill=WAIT))
            out.append(centered(s, 5.8, x, y + 1.5, cell_w, cell_h))

    row(24, "파티션 0", ["민수 주문", "민수 주문", "민수 결제"], PIVOT)
    row(84, "파티션 1", ["지아 주문", "지아 결제"], SMALL)
    out.append(box(1, 42, 36, 26))
    out.append(text("주문 앱", 6.5, 19, 53, "middle"))
    out.append(text("(생산자)", 5.5, 19, 62, "middle"))
    out.append(arrow(37, 48, 49, 34, ORANGE))
    out.append(arrow(37, 62, 49, 92, BLUE))
    out.append(text("키 민수", 5.2, 30, 36, "middle", ORANGE))
    out.append(text("키 지아", 5.2, 30, 78, "middle", BLUE))
    x_of = lambda k: x0 + k * (cell_w + 3) + cell_w / 2
    out.append(arrow(x_of(0), 56, x_of(0), 43, INK))
    out.append(text("통계팀: 0번부터 다시", 5.8, x_of(0) + 2, 63, "middle"))
    out.append(arrow(x_of(2), 56, x_of(2), 43, GREEN))
    out.append(text("배송팀: 2번부터", 5.8, x_of(2) + 4, 63, "middle", GREEN))
    return svg(200, 104, out)


def spark_memory() -> str:
    """Three rounds of an iterative job: MapReduce goes through the disk each time, Spark keeps the working set in memory."""
    out = []
    rows = [("맵리듀스: 매 회 디스크에 쓰고 다시 읽는다", ["디스크", "디스크", "디스크", "디스크"], [FIXED] * 4),
            ("스파크: 중간 결과를 메모리에 두고 다시 쓴다", ["디스크", "메모리", "메모리", "결과"], [FIXED, BIG, BIG, BIG])]
    for i, (title, stores, fills) in enumerate(rows):
        y = 12 + i * 44
        out.append(text(title, 6.5, 1, y - 3))
        x = 4.0
        for k in range(4):
            out.append(box(x, y, 25, 18, fills[k]))
            out.append(centered(stores[k], 6, x, y, 25, 18))
            x += 25
            if k < 3:
                out.append(arrow(x + 0.5, y + 9, x + 5.5, y + 9, INK))
                out.append(box(x + 6, y + 1, 18, 16, PIVOT, rx=8))
                out.append(centered(f"{k + 1}회", 6, x + 6, y + 1, 18, 16))
                out.append(arrow(x + 24.5, y + 9, x + 29.5, y + 9, INK))
                x += 30
    return svg(200, 12 + 44 + 22, out)


def spark_wordcount() -> str:
    """Word count on two computers: split, pair each word with 1, then add the pairs that share a word."""
    colors = {"사과": (PIVOT, ORANGE), "배": (BIG, GREEN)}
    cols = [(36.0, 72.0, "컴퓨터 1", "사과 배", ["사과", "배"]), (116.0, 82.0, "컴퓨터 2", "배 사과 배", ["배", "사과", "배"])]
    out = []
    labels = [("입력", 20), ("1 쪼개기", 52), ("2 (단어, 1)", 84), ("3 더하기", 122)]
    for s, y in labels:
        out.append(text(s, 6, 1, y + 2))
    results = {"사과": (52.0, 112.0), "배": (132.0, 112.0)}
    for x0, w, title, line, ws in cols:
        out.append(text(title, 6.5, x0 + w / 2, 8, "middle"))
        out.append(box(x0, 12, w, 16, FIXED))
        out.append(centered(line, 6.5, x0, 12, w, 16))
        n = len(ws)
        cw = (w - (n - 1) * 3) / n
        for k, word in enumerate(ws):
            cx = x0 + k * (cw + 3)
            fill, ink = colors[word]
            out.append(arrow(cx + cw / 2, 28.5, cx + cw / 2, 43.5, INK))
            out.append(box(cx, 44, cw, 16, fill))
            out.append(centered(word, 6.2, cx, 44, cw, 16))
            out.append(arrow(cx + cw / 2, 60.5, cx + cw / 2, 75.5, ink))
            out.append(box(cx, 76, cw, 16, fill))
            out.append(centered(f"({word},1)", 5.6, cx, 76, cw, 16))
            rx, ry = results[word]
            out.append(arrow(cx + cw / 2, 92.5, rx + 18, ry - 0.5, ink))
    for word, (rx, ry) in results.items():
        fill, _ = colors[word]
        out.append(box(rx, ry, 36, 18, fill, width=1.2))
        out.append(centered(f"{word}: {2 if word == '사과' else 3}", 6.8, rx, ry, 36, 18))
    return svg(200, 132, out)


def avl_chain() -> str:
    """The same keys 1..5 inserted in order: a plain BST becomes a chain, an AVL tree stays short."""
    out = [text("보통 이진 탐색 트리", 6.5, 48, 8, "middle"), text("AVL 트리", 6.5, 152, 8, "middle")]
    chain = {k: (14 + (k - 1) * 17.0, 22 + (k - 1) * 17.0) for k in range(1, 6)}
    out += tree(chain, [(1, 2), (2, 3), (3, 4), (4, 5)], {k: PIVOT for k in chain}, path=[1, 2, 3, 4, 5])
    avl = {2: (150.0, 22.0), 1: (128.0, 44.0), 4: (172.0, 44.0), 3: (160.0, 66.0), 5: (184.0, 66.0)}
    out += tree(avl, [(2, 1), (2, 4), (4, 3), (4, 5)], {2: PIVOT, 4: PIVOT, 5: PIVOT}, path=[2, 4, 5])
    out.append(text("높이 5: 5를 찾으려면 5번 비교", 6, 48, 106, "middle", ORANGE))
    out.append(text("높이 3: 3번 비교", 6, 152, 106, "middle", ORANGE))
    return svg(200, 112, out)


def avl_rotations() -> str:
    """Two left rotations while inserting 1..5. Arrows link each moved node to its new place."""
    out = []
    sections = [
        ("1) 1, 2, 3을 넣으면 1이 +2로 기운다: 1에서 왼쪽 회전", 0.0,
         {1: (24.0, 22.0), 2: (44.0, 42.0), 3: (64.0, 62.0)}, [(1, 2), (2, 3)],
         {2: (160.0, 22.0), 1: (140.0, 42.0), 3: (180.0, 42.0)}, [(2, 1), (2, 3)],
         1, [(1, ORANGE), (2, BLUE)]),
        ("2) 4, 5를 넣으면 3이 먼저 +2가 된다: 3에서 왼쪽 회전", 80.0,
         {2: (30.0, 22.0), 1: (14.0, 40.0), 3: (46.0, 40.0), 4: (62.0, 58.0), 5: (78.0, 76.0)},
         [(2, 1), (2, 3), (3, 4), (4, 5)],
         {2: (160.0, 22.0), 1: (140.0, 40.0), 4: (180.0, 40.0), 3: (168.0, 58.0), 5: (192.0, 58.0)},
         [(2, 1), (2, 4), (4, 3), (4, 5)],
         3, [(3, ORANGE), (4, BLUE)]),
    ]
    for title, dy, before, be, after, ae, tilted, moves in sections:
        shift = lambda nodes: {k: (x, y + dy) for k, (x, y) in nodes.items()}
        b, a = shift(before), shift(after)
        out.append(text(title, 6.2, 1, dy + 8))
        out += tree(b, be, {tilted: PIVOT, moves[1][0]: SMALL})
        out += tree(a, ae, {tilted: PIVOT, moves[1][0]: SMALL})
        tx, ty = b[tilted]
        out.append(text("+2", 6, tx + 9, ty - 4, fill=ORANGE))
        for key, color in moves:
            out.append(edge_arrow(b[key], a[key], 7.5, color))
    return svg(200, 80 + 84, out)


def aws_autoscaling() -> str:
    """Renting servers for a sale day versus owning enough for the busiest day (made-up numbers)."""
    out = []
    cols = [("평소", 2), ("할인 행사 날", 6), ("다음 날", 2)]
    xs = [72.0, 128.0, 184.0]
    for (title, _), cx in zip(cols, xs):
        out.append(text(title, 6.3, cx, 8, "middle"))

    def servers(cx: float, y: float, used: int, total: int, fresh: int = 0) -> None:
        for k in range(total):
            x = cx - 16 + (k % 3) * 11
            yy = y + (k // 3) * 13
            if k < used - fresh:
                fill, stroke = SMALL, INK
            elif k < used:
                fill, stroke = BIG, INK
            else:
                fill, stroke = "#ffffff", WAIT
            out.append(box(x, yy, 9, 11, fill, stroke, 0.6, 1))

    out.append(text("AWS에서", 6.3, 1, 24))
    out.append(text("빌릴 때", 6.3, 1, 32))
    for (title, n), cx in zip(cols, xs):
        servers(cx, 14, n, n, fresh=4 if n == 6 else 0)
        out.append(text(f"{n}대 요금", 5.6, cx, 48, "middle"))
    out.append(arrow(xs[0] + 7, 26, xs[1] - 19, 26, GREEN))
    out.append(text("4대 빌림", 5.2, (xs[0] + xs[1]) / 2 - 6, 22, "middle", GREEN))
    out.append(arrow(xs[1] + 19, 26, xs[2] - 19, 26, ORANGE))
    out.append(text("4대 반납", 5.2, (xs[1] + xs[2]) / 2, 22, "middle", ORANGE))

    out.append(text("직접 살 때", 6.3, 1, 72))
    for (title, n), cx in zip(cols, xs):
        servers(cx, 60, n, 6)
        out.append(text("6대 유지", 5.6, cx, 94, "middle"))
    legend = [(SMALL, INK, "쓰는 서버"), (BIG, INK, "새로 빌린 서버"), ("#ffffff", WAIT, "노는 서버")]
    x = 1.0
    for fill, stroke, label in legend:
        out.append(box(x, 101, 7, 8, fill, stroke, 0.6, 1))
        out.append(text(label, 5.8, x + 9, 107.5))
        x += 9 + words().width(label, 5.8) + 8
    return svg(200, 112, out)


FIGURE_MAKERS = {
    "quicksort-steps": quicksort,
    "angular-binding": angular_binding,
    "kafka-partitions": kafka_partitions,
    "spark-memory": spark_memory,
    "spark-wordcount": spark_wordcount,
    "avl-chain": avl_chain,
    "avl-rotations": avl_rotations,
    "aws-autoscaling": aws_autoscaling,
}


def load_batches() -> None:
    """Add FIGURE_MAKERS from scripts\\figs\\*.py; each batch keeps its figures in its own file.

    The scripts are packed into 7z\\figures.7z after each render; missing ones are restored first.
    A file without FIGURE_MAKERS (a whole-batch generator) is not imported: running it would rewrite drafts."""
    import importlib.util
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(ROOT))
    from encyclopedia import assets
    assets.restore(ROOT, here / "figs", "*.py")
    sys.path.insert(0, str(here))
    for file in sorted((here / "figs").glob("*.py")):
        if "FIGURE_MAKERS" not in file.read_text(encoding="utf-8"):
            continue
        spec = importlib.util.spec_from_file_location(f"figs_{file.stem}", file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, maker in module.FIGURE_MAKERS.items():
            if name in FIGURE_MAKERS:
                raise SystemExit(f"duplicate figure name {name} in {file.name}")
            FIGURE_MAKERS[name] = maker


def main(names: list[str]) -> None:
    load_batches()
    for name in names or FIGURE_MAKERS:
        (FIGURES / f"{name}.svg").write_text(FIGURE_MAKERS[name](), encoding="utf-8")
        print(f"figures\\{name}.svg")


if __name__ == "__main__":
    main(sys.argv[1:])
