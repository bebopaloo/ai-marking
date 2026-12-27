import shutil

import pytest

from marking import paper
from marking.paper import SOURCE, PaperError, body, newest_chromium, page

PAPER = SOURCE.read_text(encoding="utf-8")


def test_the_real_paper_builds_with_its_diagram_drafts_and_links():
    html = page(PAPER, "")
    assert "<svg" in html and "mermaid" not in html
    # Each draft note in the paper shows as a note. The author removes the notes when the text is final.
    assert html.count('class="draft"') == PAPER.count("> DRAFT:")
    assert 'rel="icon" type="image/svg+xml" href="./favicon.svg"' in html
    assert 'href="./index.html"' in html and 'href="./whitepaper.pdf"' in html


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("G[Release]", "G[Release to pupils]"),
        ("    D -.-> M\n", ""),
        ("    D -.-> M\n", "    D --> M\n"),
        ("    D -.-> M\n", "    D -.-> M\n    M --> Z[New step]\n"),
    ],
)
def test_a_changed_diagram_fails_the_build(old, new):
    assert old in PAPER
    with pytest.raises(PaperError):
        body(PAPER.replace(old, new))


def test_an_image_and_the_italic_text_below_it_become_a_figure():
    html = body(PAPER + "\n![A screen](images/a.png)\n\n*The **first** screen.*\n")
    caption = "<figcaption>The <strong>first</strong> screen.</figcaption>"
    assert f'<figure class="shot"><img src="images/a.png" alt="A screen" />{caption}</figure>' in html


def test_the_images_are_copied_and_old_ones_are_removed(tmp_path):
    (tmp_path / "docs/images").mkdir(parents=True)
    (tmp_path / "docs/images/new.png").write_bytes(b"new")
    (tmp_path / "out/images").mkdir(parents=True)
    (tmp_path / "out/images/old.png").touch()
    paper.copy_images('<img src="images/new.png" alt="" />', tmp_path / "docs", tmp_path / "out")
    assert [p.name for p in (tmp_path / "out/images").iterdir()] == ["new.png"]
    for name in ("images/missing.png", "../secret.png", "https://example.com/a.png"):
        with pytest.raises(PaperError, match="cannot find this image"):
            paper.copy_images(f'<img src="{name}" alt="" />', tmp_path / "docs", tmp_path / "out")


def test_each_table_cell_names_its_column():
    table = "| Measure | Result |\n|---|---|\n| Model | Claude |\n"
    html = body(PAPER + "\n" + table)
    assert '<td data-label="Measure">Model</td>' in html
    assert '<td data-label="Result">Claude</td>' in html


def test_the_newest_chromium_wins_by_number(tmp_path):
    for number in ("999", "1255"):
        program = tmp_path / f"chromium-{number}" / "mac" / "Chrome.app" / "Contents" / "MacOS" / "Chrome"
        program.parent.mkdir(parents=True)
        program.touch()
    assert "chromium-1255" in str(newest_chromium(tmp_path))


def test_the_build_writes_the_page_and_the_pdf(tmp_path):
    shutil.copytree(SOURCE.parent / "images", tmp_path / "docs/images")
    source = tmp_path / "docs/whitepaper.md"
    source.write_text(PAPER, encoding="utf-8")
    paper.main(["--source", str(source), "--out", str(tmp_path)])
    web_page = (tmp_path / "whitepaper.html").read_text()
    assert web_page.count("@font-face") == 3 and "<svg" in web_page
    pdf = (tmp_path / "whitepaper.pdf").read_bytes()
    assert pdf.startswith(b"%PDF") and b"(D:20000101000000" in pdf
    assert source.with_suffix(".pdf").read_bytes() == pdf


@pytest.mark.parametrize(
    ("text", "words"),
    [
        (PAPER.replace("# ", "", 1), "the paper needs a '# ' title"),
        (PAPER.replace("```mermaid", "```"), "expected one mermaid diagram, found 0"),
        (PAPER.replace("flowchart", "graph"), "must be a mermaid flowchart"),
        (PAPER.replace("    D -.-> M\n", "    D to M\n"), "cannot read this diagram line: D to M"),
    ],
)
def test_a_faulty_paper_stops_the_build(tmp_path, text, words):
    source = tmp_path / "paper.md"
    source.write_text(text)
    with pytest.raises(SystemExit, match="Paper build failed") as error:
        paper.main(["--source", str(source), "--out", str(tmp_path / "out")])
    assert words in str(error.value)
    assert not (tmp_path / "out").exists()


def test_the_build_needs_a_chromium(tmp_path):
    with pytest.raises(PaperError, match="no Playwright Chromium"):
        newest_chromium(tmp_path)


def test_two_prints_of_one_paper_give_the_same_file():
    first = b"/CreationDate (D:20261227101112+00'00') node00000007 node00000031 node00000007"
    second = b"/CreationDate (D:20270101000000+00'00') node00000020 node00000044 node00000020"
    assert paper.steady(first) == paper.steady(second)
    assert len(paper.steady(first)) == len(first)
