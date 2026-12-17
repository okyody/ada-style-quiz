import pytest

from ada_agent.engine import (
    DIMENSIONS,
    QUIZ_QUESTIONS,
    QUIZ_TOTAL,
    TEMPERAMENT_ORDER,
    TEMPERAMENT_RESULTS,
    build_report,
    score_answers,
)


def neutral_answers():
    return {
        question["id"]: next(
            option["id"]
            for option in question["options"]
            if option["type"] is None
        )
        for question in QUIZ_QUESTIONS
    }


# Explicit complete answer fixtures independently exercise the source weights.
@pytest.mark.parametrize(
    "main,letters,expected",
    [
        (
            "cool",
            "c a b c b c c a c b c a a c c",
            {"cool": 9, "relaxed": 0, "vivid": 0, "neat": 0},
        ),
        (
            "relaxed",
            "b a a c c a b c b c a c c a a",
            {"cool": 0, "relaxed": 12, "vivid": 0, "neat": 0},
        ),
        (
            "vivid",
            "c b c b c b c b c a c c b c b",
            {"cool": 0, "relaxed": 0, "vivid": 11, "neat": 0},
        ),
        (
            "neat",
            "c c c a a c a c a c b b c b c",
            {"cool": 0, "relaxed": 0, "vivid": 0, "neat": 11},
        ),
    ],
)
def test_each_primary_style(main, letters, expected):
    answers = {
        f"q{index}": f"q{index}{letter}"
        for index, letter in enumerate(letters.split(), 1)
    }
    assert len(answers) == QUIZ_TOTAL
    result = score_answers(answers)
    assert result["main"] == main
    assert result["scores"] == expected
    assert result["sub"] == ("relaxed" if main == "cool" else "cool")


def test_all_neutral_options_add_zero():
    result = score_answers(neutral_answers())
    assert result == {
        "scores": dict.fromkeys(TEMPERAMENT_ORDER, 0),
        "main": "cool",
        "sub": "relaxed",
    }


def test_missing_answers_are_permitted():
    assert score_answers({}) == score_answers(neutral_answers())
    assert score_answers({"q1": "q1a"})["scores"]["cool"] == 2


def test_positive_four_way_tie_uses_source_order():
    result = score_answers({
        "q1": "q1a",   # cool +2
        "q3": "q3a",   # relaxed +2
        "q2": "q2b",   # vivid +2
        "q4": "q4a",   # neat +2
    })
    assert result["scores"] == dict.fromkeys(TEMPERAMENT_ORDER, 2)
    assert (result["main"], result["sub"]) == ("cool", "relaxed")


def test_tie_order_also_applies_below_first_place():
    result = score_answers({
        "q2": "q2b",   # vivid +2
        "q4": "q4a",   # neat +2
    })
    assert (result["main"], result["sub"]) == ("vivid", "neat")
    result = score_answers({
        "q3": "q3a",   # relaxed +2
        "q4": "q4a",   # neat +2
    })
    assert (result["main"], result["sub"]) == ("relaxed", "neat")


@pytest.mark.parametrize(
    "answers",
    [
        None,
        [],
        "q1a",
        42,
        {"q99": "q99a"},
        {1: "q1a"},
        {"q1": "q2b"},
        {"q1": "a"},
        {"q1": "q1d"},
        {"q1": ""},
        {"q1": None},
        {"q1": 1},
        {"q1": ["q1a"]},
    ],
)
def test_invalid_inputs_raise_value_error(answers):
    with pytest.raises(ValueError):
        score_answers(answers)


def test_score_does_not_modify_input():
    answers = {"q1": "q1a", "q2": "q2b"}
    before = answers.copy()
    assert score_answers(answers) == score_answers(answers)
    assert answers == before


def test_source_question_structure():
    assert QUIZ_TOTAL == 15
    assert len(DIMENSIONS) == 5
    for dimension in DIMENSIONS:
        assert sum(
            question["dimension_index"] == dimension
            for question in QUIZ_QUESTIONS
        ) == 3
    for question in QUIZ_QUESTIONS:
        assert len(question["options"]) == 3
        assert sorted(option["score"] for option in question["options"]) == [0, 1, 2]
        assert sum(option["type"] is None for option in question["options"]) == 1


def test_report_has_three_formulas_and_pitfalls_without_mutating_profiles():
    report = build_report({"q1": "q1a"})
    assert len(report["main_profile"]["formulas"]) == 3
    assert len(report["main_profile"]["pitfalls"]) == 3
    assert report["sub_tip"]
    report["main_profile"]["formulas"][0]["top"] = "Changed"
    assert TEMPERAMENT_RESULTS["cool"]["formulas"][0]["top"] != "Changed"
