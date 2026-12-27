"""The tidy example that a pupil sees."""

from PIL import Image

from marking import tidy


def test_the_example_has_the_names_that_the_app_reads(desk, same):
    (desk / "data/tidy-example.json").unlink()
    tidy.main()
    # The list of names, because a Mac also finds a file with other capital letters.
    assert "tidy-example.json" in {p.name for p in (desk / "data").iterdir()}
    assert "tidy-example.webp" in {p.name for p in (desk / "web/public/data").iterdir()}
    same("data/tidy-example.json")
    with Image.open(desk / "web/public/data/tidy-example.webp") as image:
        assert image.size == (900, tidy.HEIGHT)
        writing = image.convert("L").crop((60, 65, 900, 300))
        assert writing.getextrema()[0] < 80  # The page holds dark writing below the question.
