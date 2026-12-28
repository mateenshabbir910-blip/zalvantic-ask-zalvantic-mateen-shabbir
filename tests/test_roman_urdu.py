import pytest

from askz.roman_urdu import normalize_roman_urdu


@pytest.mark.parametrize(
    "query, expected",
    [
        (
            "Zalvantic kia services provide krta hai",
            "zalvantic kya services provide karta hai",
        ),
        (
            "Zalvantic konsi khidmaat deta hai",
            "zalvantic kaunsi services deta hai",
        ),
        (
            "software kaisay banatay hain",
            "software kaise develop hain",
        ),
        (
            "software ki qeemat kya hai",
            "software ki price kya hai",
        ),
        (
            "kya koi discount ya chhoot milti hai",
            "kya koi discount ya discount milti hai",
        ),
        (
            "Python backend development",
            "python backend development",
        ),
        (
            "CUSTOM SOFTWARE!",
            "custom software",
        ),
        (
            "",
            "",
        ),
    ],
)
def test_normalize_roman_urdu(query, expected):
    assert normalize_roman_urdu(query) == expected


def test_unknown_words_are_preserved():
    query = "Zalvantic xyz service"
    assert normalize_roman_urdu(query) == "zalvantic xyz service"


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError, match="query must be a string"):
        normalize_roman_urdu(None)
