"""Turns docs/whitepaper.md into a web page and a PDF for the app. A copy of the PDF goes beside the Markdown.

The styles, the fonts and the diagram are inside the page. The screenshots are files beside it, in images/.
A Chromium browser that Playwright already installed prints the PDF, so the build downloads nothing.

Run: uv run python -m marking.paper
"""

from __future__ import annotations

import argparse
import base64
import html
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt

from marking.contracts import ROOT

SOURCE = ROOT / "docs" / "whitepaper.md"
OUT = ROOT / "web" / "public"
FONTS = ROOT / "web" / "node_modules" / "@fontsource"
BROWSERS = Path.home() / "Library" / "Caches" / "ms-playwright"

MERMAID = re.compile(r"^```mermaid\n(.*?)^```\n", re.M | re.S)
NODE = r"([A-Z])(?:\[([^\]]+)\])?"
# An image, and the paragraph in italics below it, become a figure with a caption.
FIGURE = re.compile(r'<p>(<img src="[^"]+" alt="[^"]*" />)</p>\n<p><em>(.*?)</em></p>')
EDGE = re.compile(rf"^{NODE}\s*(-->|-\.->)\s*{NODE}$")


class PaperError(Exception):
    """The page or the PDF cannot be built correctly."""


@dataclass(frozen=True)
class Node:
    lines: tuple[str, ...]  # the label, split to fit the box
    x: int  # centre
    y: int  # top
    w: int

    @property
    def h(self) -> int:
        return 24 + 18 * len(self.lines)

    @property
    def label(self) -> str:
        return " ".join(self.lines)


# The drawing of the diagram: the marking on the left, the patterns on the right. It is readable on a phone.
NODES = {
    "A": Node(("Assessment pages",), 90, 6, 150),
    "B": Node(("Tidiness check",), 90, 78, 150),
    "R": Node(("Ask for a", "tidier copy"), 270, 69, 150),
    "C": Node(("Claude marks", "with the scheme"), 90, 158, 150),
    "F": Node(("Teacher checks", "flags and sample"), 90, 254, 150),
    "G": Node(("Release",), 90, 354, 150),
    "H": Node(("Pupil: feedback", "and a next step"), 90, 440, 150),
    "P": Node(("Claude proposes", "habits"), 270, 158, 150),
    "N": Node(("Claude counts them", "in the class"), 270, 254, 150),
    "D": Node(("Code compares", "with the class"), 270, 347, 150),
    "S": Node(("Teacher shares", "a pattern"), 270, 440, 150),
    "K": Node(("Answer key",), 90, 544, 150),
    "M": Node(("Evaluation", "only"), 270, 535, 150),
}
# (from, to, dotted) and the line that the edge follows.
EDGES = {
    ("A", "B", False): "M90 48 V76",
    ("B", "R", False): "M165 99 H193",
    ("B", "C", False): "M90 120 V156",
    ("C", "F", False): "M90 218 V252",
    ("F", "G", False): "M90 314 V352",
    ("G", "H", False): "M90 396 V438",
    ("C", "P", False): "M165 188 H193",
    ("P", "N", False): "M270 218 V252",
    ("N", "D", False): "M270 314 V345",
    ("D", "S", False): "M270 407 V438",
    ("S", "H", False): "M195 470 H167",
    ("K", "M", True): "M165 565 H193",
    ("C", "M", True): "M15 188 H6 V608 H270 V597",
    ("D", "M", True): "M345 377 H354 V565 H347",
}


def parse_mermaid(source: str) -> tuple[dict[str, str], set[tuple[str, str, bool]]]:
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if not lines or not lines[0].startswith("flowchart"):
        raise PaperError("the diagram must be a mermaid flowchart")
    labels: dict[str, str] = {}
    edges = set()
    for line in lines[1:]:
        match = EDGE.match(line)
        if not match:
            raise PaperError(f"cannot read this diagram line: {line}")
        start, start_label, arrow, end, end_label = match.groups()
        for node, label in ((start, start_label), (end, end_label)):
            if label:
                labels[node] = label
        edges.add((start, end, arrow == "-.->"))
    return labels, edges


def diagram(source: str) -> str:
    """The SVG for the diagram. It fails if the Markdown no longer says what the drawing shows."""
    labels, edges = parse_mermaid(source)
    drawn = {key: node.label for key, node in NODES.items()}
    if labels != drawn or edges != set(EDGES):
        changed = sorted(set(labels.items()) ^ set(drawn.items())) + sorted(edges ^ set(EDGES))
        raise PaperError(f"the diagram changed. Update NODES and EDGES in paper.py. Differences: {changed}")

    paths = "".join(
        f'<path class="edge{" dotted" if dotted else ""}" d="{d}" marker-end="url(#arrow)"/>'
        for (_, _, dotted), d in EDGES.items()
    )
    boxes = []
    for key, node in NODES.items():
        kind = "box side" if key in "KM" else "box"
        text = "".join(
            f'<text x="{node.x}" y="{node.y + 26 + 18 * i}">{html.escape(line)}</text>'
            for i, line in enumerate(node.lines)
        )
        boxes.append(
            f'<rect class="{kind}" x="{node.x - node.w // 2}" y="{node.y}" '
            f'width="{node.w}" height="{node.h}" rx="8"/>{text}'
        )
    steps = ". ".join(
        f"{drawn[a]} leads to {drawn[b]}{' (evaluation only)' if dotted else ''}" for a, b, dotted in EDGES
    )
    return (
        '<figure class="diagram"><svg viewBox="0 0 360 616" role="img" '
        'aria-labelledby="flow-title flow-desc">'
        '<title id="flow-title">How an assessment moves through the prototype</title>'
        f'<desc id="flow-desc">{html.escape(steps)}.</desc>'
        '<defs><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
        'markerUnits="userSpaceOnUse" orient="auto"><path class="head" d="M0 0 L8 4 L0 8 Z"/></marker></defs>'
        f"{paths}{''.join(boxes)}</svg>"
        "<figcaption>Solid lines show the solution. "
        "Dotted lines show the evaluation only.</figcaption></figure>"
    )


def body(markdown: str) -> str:
    """The Markdown as HTML, with the diagram drawn and the draft notes and tables marked up."""
    blocks = MERMAID.findall(markdown)
    if len(blocks) != 1:
        raise PaperError(f"expected one mermaid diagram, found {len(blocks)}")
    drawing = diagram(blocks[0])
    page = MarkdownIt("commonmark").enable("table").render(MERMAID.sub("DIAGRAM-HERE\n", markdown))
    page = page.replace("<p>DIAGRAM-HERE</p>", drawing)
    page = FIGURE.sub(r'<figure class="shot">\1<figcaption>\2</figcaption></figure>', page)
    page = page.replace("<h2>Appendix", '<h2 class="appendix">Appendix')
    page = re.sub(r"<blockquote>\n(?=<p>DRAFT:)", '<blockquote class="draft">\n', page)

    def label_cells(table: re.Match[str]) -> str:
        # On a phone each row becomes a block, so every cell carries the name of its column.
        heads = [re.sub("<[^>]+>", "", h) for h in re.findall(r"<th>(.*?)</th>", table[0])]

        def row(match: re.Match[str]) -> str:
            names = iter(heads)
            return re.sub("<td>", lambda _: f'<td data-label="{next(names)}">', match[0])

        return re.sub(r"<tr>.*?</tr>", row, table[0], flags=re.S)

    return re.sub(r"<table>.*?</table>", label_cells, page, flags=re.S)


def font_faces(fonts: Path = FONTS) -> str:
    faces = []
    for family, folder, weight in (
        ("Lexend", "lexend", 600),
        ("Atkinson Hyperlegible", "atkinson-hyperlegible", 400),
        ("Atkinson Hyperlegible", "atkinson-hyperlegible", 700),
    ):
        path = fonts / folder / "files" / f"{folder}-latin-{weight}-normal.woff2"
        data = base64.b64encode(path.read_bytes()).decode()
        faces.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "".join(faces)


STYLE = """
:root { --ink: #16203a; --muted: #4b566f; --line: #d5dbea; --cover: #2340b8; --cover-dark: #1a3193;
  --tint: #dfe6fb; --pen-dark: #a93409; --pen-pale: #ffe6d3; }
* { box-sizing: border-box; min-width: 0; }
body { margin: 0; background: #fff; color: var(--ink);
  font: 17px/1.6 'Atkinson Hyperlegible', Verdana, sans-serif; }
nav { background: var(--cover); padding: 8px 16px; display: flex; flex-wrap: wrap; gap: 8px 24px;
  justify-content: space-between; }
nav a { color: #fff; font-weight: 700; min-height: 44px; display: inline-flex; align-items: center; }
main { max-width: 760px; margin: 0 auto; padding: 32px 20px 64px; overflow-wrap: break-word; }
h1, h2 { font-family: Lexend, Verdana, sans-serif; font-weight: 600; line-height: 1.25;
  color: var(--cover-dark); }
h1 { font-size: 34px; margin: 0 0 20px; }
h2 { font-size: 23px; margin: 40px 0 12px; padding-top: 12px; border-top: 2px solid var(--tint); }
p, ul { margin: 0 0 14px; }
a { color: var(--cover); }
a:focus-visible { outline: 3px solid #c2410c; outline-offset: 2px; }
code { font-size: 0.92em; background: var(--tint); padding: 1px 5px; border-radius: 4px; }
blockquote { margin: 0 0 16px; }
blockquote.draft { background: var(--pen-pale); color: var(--pen-dark); font-weight: 700;
  border-left: 5px solid var(--pen-dark); padding: 8px 14px; }
blockquote.draft p { margin: 0; }
table { width: 100%; border-collapse: collapse; margin: 0 0 18px; font-size: 15px; line-height: 1.45; }
th, td { text-align: left; vertical-align: top; padding: 8px 10px; border: 1px solid var(--line); }
th { background: var(--tint); color: var(--cover-dark); }
.diagram { margin: 24px auto; max-width: 460px; }
.diagram svg { display: block; width: 100%; height: auto; }
.diagram text { font-size: 14px; text-anchor: middle; fill: var(--ink); }
.diagram .box { fill: var(--tint); stroke: var(--cover); stroke-width: 1.5; }
.diagram .side { fill: #fff; stroke-dasharray: 5 3; }
.diagram .edge { fill: none; stroke: var(--cover-dark); stroke-width: 1.5; }
.diagram .dotted { stroke-dasharray: 3 3; }
.diagram .head { fill: var(--cover-dark); }
.shot { margin: 0 0 32px; }
.shot img { display: block; width: 100%; height: auto; border: 1px solid var(--line); border-radius: 6px; }
.shot figcaption { text-align: left; }
figcaption { font-size: 14px; color: var(--muted); text-align: center; margin-top: 8px; }
@media screen and (max-width: 600px) {
  body { font-size: 16px; }
  h1 { font-size: 27px; } h2 { font-size: 21px; }
  main { padding: 24px 16px 48px; }
  table, tbody, tr, td { display: block; }
  thead { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  tr { border: 1px solid var(--line); border-radius: 8px; margin-bottom: 10px; overflow: hidden; }
  td { border: 0; padding: 6px 12px; }
  td:first-child { background: var(--tint); font-weight: 700; }
  td:not(:first-child)::before { content: attr(data-label); display: block; font-size: 12px;
    font-weight: 700; color: var(--muted); }
}
@media print {
  nav { display: none; }
  body { font-size: 10.5pt; line-height: 1.45; }
  main { max-width: none; padding: 0; }
  h1 { font-size: 22pt; } h2 { font-size: 14pt; margin-top: 20px; }
  h1, h2, h3 { break-after: avoid; }
  p, li { orphans: 3; widows: 3; }
  table { font-size: 9.5pt; }
  th, td { padding: 4px 7px; }
  table, tr, figure, blockquote { break-inside: avoid; }
  .appendix { break-before: page; border-top: 0; margin-top: 0; padding-top: 0; }
  .shot { margin-bottom: 7mm; }
  figcaption { font-size: 9pt; line-height: 1.35; }
  p:has(+ table) { break-after: avoid; }
  blockquote { break-after: avoid; }
  .diagram { max-width: 330px; margin: 12px auto; }
  a { color: var(--cover-dark); }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
}
"""


def page(markdown: str, fonts: str) -> str:
    title = re.search(r"^# (.+)$", markdown, re.M)
    if not title:
        raise PaperError("the paper needs a '# ' title")
    return (
        '<!doctype html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex">\n'
        '<link rel="icon" type="image/svg+xml" href="./favicon.svg">\n'
        f"<title>{html.escape(title[1])}</title>\n<style>{fonts}{STYLE}</style>\n</head>\n<body>\n"
        '<nav aria-label="Paper"><a href="./index.html">Back to the app</a>'
        '<a href="./whitepaper.pdf" download>Download the PDF</a></nav>\n'
        f"<main>\n{body(markdown)}</main>\n</body>\n</html>\n"
    )


def newest_chromium(cache: Path = BROWSERS) -> Path:
    found = []
    for folder in cache.glob("chromium-*"):
        number = folder.name.removeprefix("chromium-")
        for program in folder.glob("*/*.app/Contents/MacOS/*"):
            if number.isdigit():
                found.append((int(number), program))
    if not found:
        raise PaperError(f"no Playwright Chromium in {cache}")
    return max(found)[1]


PRINT_SCRIPT = """
const { chromium } = require('@playwright/test');
const [executablePath, source, target] = process.argv.slice(1);
(async () => {
  const browser = await chromium.launch({ executablePath });
  const page = await browser.newPage();
  await page.goto(require('url').pathToFileURL(source).href);
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: target, format: 'A4', printBackground: true, tagged: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;text-align:center;font:9px Verdana,sans-serif;color:#4b566f">'
      + 'Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
    margin: { top: '16mm', bottom: '18mm', left: '17mm', right: '17mm' },
  });
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
"""


def print_pdf(source: Path, target: Path) -> None:
    subprocess.run(
        ["node", "-e", PRINT_SCRIPT, str(newest_chromium()), str(source), str(target)],
        cwd=ROOT / "web",
        check=True,
        timeout=120,
    )
    target.write_bytes(steady(target.read_bytes()))


def steady(pdf: bytes) -> bytes:
    """Fix the parts that Chromium changes on each print, so one paper always gives one file.

    Each new value has the length of the old one, so the offsets inside the PDF stay correct.
    """
    pdf = re.sub(rb"(/(?:CreationDate|ModDate) \(D:)\d{14}", rb"\g<1>20000101000000", pdf)
    # Table cells have numbered names. Keep their order, and count from one.
    names = {name: b"node%08d" % i for i, name in enumerate(sorted(set(re.findall(rb"node\d{8}", pdf))), 1)}
    return re.sub(rb"node\d{8}", lambda match: names[match[0]], pdf)


def copy_images(text: str, folder: Path, out: Path) -> None:
    """Put the images that the page shows beside it, and no others."""
    shutil.rmtree(out / "images", ignore_errors=True)
    for name in re.findall(r'<img src="([^"]+)"', text):
        if not re.fullmatch(r"images/[\w-]+\.png", name) or not (folder / name).is_file():
            raise PaperError(f"cannot find this image: {name}")
        (out / "images").mkdir(exist_ok=True)
        shutil.copyfile(folder / name, out / name)


def build(source: Path = SOURCE, out: Path = OUT) -> None:
    text = page(source.read_text(encoding="utf-8"), font_faces())
    out.mkdir(parents=True, exist_ok=True)
    copy_images(text, source.parent, out)
    web_page, pdf = out / "whitepaper.html", out / "whitepaper.pdf"
    web_page.write_text(text, encoding="utf-8")
    print_pdf(web_page.resolve(), pdf.resolve())
    shutil.copyfile(pdf, source.with_suffix(".pdf"))
    print(f"Wrote {web_page.name} and {pdf.name}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the whitepaper page and PDF.")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    try:
        build(args.source, args.out)
    except PaperError as error:
        raise SystemExit(f"Paper build failed: {error}") from error


if __name__ == "__main__":
    main()
