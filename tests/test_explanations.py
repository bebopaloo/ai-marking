import csv
import json
import random

import pytest

from marking import explanations as ex
from marking.explanations import CORRECT, OPTION, OWN, READY, UNCLEAR, Kind, Kinds, Pick, Record, Row

WORDS = "add half piece shade count whole share double line left right number equal part total take".split()


def invented(question: str, count: int = 300) -> list[Row]:
    """Texts that code makes. None of them is from the data."""
    rng = random.Random(question)
    rows = []
    for n in range(count):
        label = rng.choice(["WNB", "Incomplete", CORRECT, CORRECT, UNCLEAR, UNCLEAR])
        rows.append(
            Row(
                id=int(question) * 1000 + n,
                question=question,
                text=f"Question {question}",
                chose="A" if label == CORRECT else rng.choice("BC"),
                wrote=" ".join(rng.choices(WORDS, k=9)),
                label=label,
            )
        )
    return rows


ROWS = invented("1") + invented("2")
PICKS = [p for q in ("1", "2") for p in ex.pick([r for r in ROWS if r.question == q], per_set=40)]
BY_ID = {r.id: r for r in ROWS}
LISTS = [
    Kinds(question=q, topic="Parts", kinds=[Kind(name="a", means="b"), Kind(name="c", means="d")])
    for q in "12"
]


def record_that(own, ready) -> Record:
    return Record(
        model="test",
        lists=LISTS,
        own={p.row: own(BY_ID[p.row]) for p in PICKS},
        ready={p.row: ready(BY_ID[p.row]) for p in PICKS if p.second},
    )


@pytest.mark.parametrize(
    ("category", "name", "label"),
    [
        ("True_Correct", "NA", CORRECT),
        ("False_Neither", "NA", UNCLEAR),
        ("True_Misconception", "WNB", "WNB"),
    ],
)
def test_a_label_comes_from_the_category(category, name, label):
    assert ex.label_of(category, name) == label


def test_rows_come_from_the_file(tmp_path):
    path = tmp_path / "train.csv"
    with path.open("w", newline="") as file:
        out = csv.writer(file)
        out.writerow(
            "row_id QuestionId QuestionText MC_Answer StudentExplanation Category Misconception".split()
        )
        out.writerow([7, 12, "What is it?", "A", 'one, "two"\nthree', "False_Misconception", "WNB"])
    [row] = ex.read_rows(path)
    assert (row.id, row.question, row.wrote, row.label) == (7, "12", 'one, "two"\nthree', "WNB")


def test_half_of_each_set_has_a_mistake():
    for q in ("1", "2"):
        for second in (True, False):
            group = [BY_ID[p.row] for p in PICKS if p.question == q and p.second == second]
            assert len(group) == 40
            assert sum(r.is_mistake for r in group) == 20


def test_a_paraphrase_with_a_spelling_error_is_alike():
    a = ex.pieces("Because three of the nine triangles are white, so I simplified it.")
    assert ex.are_alike(a, ex.pieces("because three of the nine triangels are white so i simplified it"))
    assert not ex.are_alike(a, ex.pieces("I counted the shaded parts and wrote them over the total"))


def test_no_two_texts_in_the_test_are_almost_the_same():
    twice = [*ROWS, *(r.model_copy(update={"id": r.id + 500, "wrote": r.wrote.upper()}) for r in ROWS)]
    texts = {r.id: ex.pieces(r.wrote) for r in twice}
    picks = ex.pick([r for r in twice if r.question == "1"], per_set=40)
    assert not any(ex.are_alike(texts[a.row], texts[b.row]) for a in picks for b in picks if a.row < b.row)


def test_the_jobs_hold_no_label(tmp_path):
    ex.find_jobs(ROWS, PICKS, tmp_path, 2)
    ex.sort_jobs(ROWS, PICKS, LISTS, tmp_path, 2, 1)
    for path in [*tmp_path.glob("find-*/question-*.json"), *tmp_path.glob("own-*/sort-*.json")]:
        text = path.read_text()
        assert "WNB" not in text and "Incomplete" not in text and "label" not in text and "second" not in text
    view = json.loads((tmp_path / "find-01" / "question-1.json").read_text())
    second = {BY_ID[p.row].wrote for p in PICKS if p.question == "1" and p.second}
    assert len(view["explanations"]) == 40
    assert not second & {e["wrote"] for e in view["explanations"]}
    ready = json.loads((tmp_path / "ready-01" / "sort-1.json").read_text())
    assert [k["name"] for k in ready["kinds"]] == ["Incomplete", "WNB"]
    assert {e["wrote"] for e in ready["explanations"]} == second


def test_sorting_is_checked(tmp_path):
    picks = [
        Pick(question="1", item=1, row=70, second=True),
        Pick(question="1", item=2, row=71, second=False),
    ]
    (tmp_path / "own-01").mkdir()
    path = tmp_path / "own-01" / "sorted-1.json"
    path.write_text('{"1": "k2", "2": "correct"}')
    assert ex.collect_sorted("own", picks, {"1": 2}, tmp_path) == ({70: "k2", 71: CORRECT}, [])
    path.write_text('{"1": "k3", "2": "correct"}')
    assert ex.collect_sorted("own", picks, {"1": 2}, tmp_path)[1]
    path.write_text('{"1": "k2"}')
    assert ex.collect_sorted("own", picks, {"1": 2}, tmp_path)[1]


def test_kappa_takes_away_the_agreement_by_chance():
    assert ex.kappa(["a", "b"], ["a", "b"]) == 1
    assert ex.kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == 0
    assert ex.kappa(["a", "a", "a", "b"], ["a", "a", "b", "b"]) == pytest.approx(0.5)


def test_a_list_with_other_names_can_be_perfect():
    """Claude's names are its own. The first set shows which label each one goes with."""
    names = {"WNB": "k2", "Incomplete": "k1", CORRECT: CORRECT, UNCLEAR: UNCLEAR}
    ready = {"Incomplete": "k1", "WNB": "k2", CORRECT: CORRECT, UNCLEAR: UNCLEAR}
    scored = ex.score(ROWS, PICKS, record_that(lambda r: names[r.label], lambda r: ready[r.label]))
    for s in scored:
        assert all(s.share(OWN)) and all(s.share(READY)) and not s.not_paired
        assert not all(s.share(OPTION))
    plus, low, high = ex.gain(scored, OWN, OPTION)
    assert 0 < low <= plus <= high
    assert "list passes" in ex.render(
        ROWS, PICKS, record_that(lambda r: names[r.label], lambda r: "k1"), scored
    )


def test_a_list_that_says_nothing_does_not_pass():
    record = record_that(lambda r: UNCLEAR, lambda r: UNCLEAR)
    scored = ex.score(ROWS, PICKS, record)
    assert any(s.not_paired for s in scored)
    assert "does not pass" in ex.render(ROWS, PICKS, record, scored)


def test_a_text_with_no_mistake_can_get_the_name_of_one():
    record = record_that(lambda r: "k1" if r.is_mistake else r.label, lambda r: "k1")
    scored = ex.score(ROWS, PICKS, record)
    assert ex.named_wrongly(scored, OWN) == (0, 40)
    assert ex.named_wrongly(scored, READY) == (40, 40)


def test_the_usual_mix_counts_each_text_by_its_share():
    record = record_that(lambda r: UNCLEAR, lambda r: r.label if not r.is_mistake else UNCLEAR)
    mix = ex.usual_mix(ROWS, PICKS, ex.score(ROWS, PICKS, record))
    share = [sum(r.is_mistake for r in ROWS if r.question == q) / 300 for q in ("1", "2")]
    assert mix[READY] == pytest.approx(1 - sum(share) / 2)


def test_the_same_text_can_have_two_labels():
    first, second = ROWS[0], ROWS[1]
    assert ex.same_text([first, first, second]) == (1, 1)
    other = first.model_copy(update={"label": "another", "wrote": first.wrote.upper()})
    assert ex.same_text([first, other, second, second]) == (2, 1)


def test_the_data_must_stay_outside_the_repository():
    with pytest.raises(SystemExit, match="outside"):
        ex.main(["report", "--train", str(ex.ROOT / "data" / "train.csv")])
