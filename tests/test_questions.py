import pytest

from marking.questions import load_assignment, verify


def test_the_real_assignment_has_no_faults():
    assert verify(load_assignment()) == []


@pytest.mark.parametrize(
    ("index", "wrong"),
    enumerate(
        ["13", "2 × 42", "3x − 12 + 2x", "x = 6", "£36 and £24", "750 kg", "£92", "60°", "14 cm", "5 miles"]
    ),
)
def test_a_wrong_answer_is_caught(index, wrong):
    assignment = load_assignment()
    question = assignment.questions[index]
    question.answer = wrong
    faults = verify(assignment)
    assert len(faults) == 1 and faults[0].startswith(f"{question.id}:")


def test_a_wrong_practice_answer_is_caught():
    assignment = load_assignment()
    assignment.questions[3].practice.accepted.append("x=5")
    assert verify(assignment) == ["q4: wrong practice answer 'x=5'"]
