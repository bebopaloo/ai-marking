import pytest

from marking.paper import SOURCE, PaperError, body, newest_chromium, page

PAPER = SOURCE.read_text(encoding="utf-8")


def test_the_real_paper_builds_with_its_diagram_drafts_and_links():
    html = page(PAPER, "")
    assert "<svg" in html and "mermaid" not in html
    # Each draft note in the paper shows as a note. The author removes the notes when the text is final.
    assert html.count('class="draft"') == PAPER.count("> DRAFT:")
    assert 'href="./index.html"' in html and 'href="./whitepaper.pdf"' in html


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("G[Release]", "G[Release to pupils]"),
        ("    E -.-> M\n", ""),
        ("    E -.-> M\n", "    E --> M\n"),
        ("    E -.-> M\n", "    E -.-> M\n    M --> Z[New step]\n"),
    ],
)
def test_a_changed_diagram_fails_the_build(old, new):
    assert old in PAPER
    with pytest.raises(PaperError):
        body(PAPER.replace(old, new))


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
