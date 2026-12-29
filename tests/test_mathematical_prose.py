"""Independent synthetic development cases. No paper or test corpus excerpts."""
import pytest

from research_dino_a.prose import blocks, word_count
from research_dino_a.scan import scan
from test_core import Fake

SENSOR = ("For every recorded sample, we compared the magnitude of |x| with the magnitude of "
          "|y| to see whether the second sensor gave consistently larger readings under the same "
          "laboratory conditions.")


@pytest.mark.parametrize("notation", ["|v| and |u|", "||v|| and ||u||", "P(A | B), P(B | C) and P(C | D)",
                                      "{n | n > 0} with {x | |x| < 1}", "a = |b| / |c|",
                                      "‖x‖ and ‖y‖", "a\tand\tb"])
def test_inline_math(notation):
    text = ("Within each experimental group we checked " + notation +
            " before fitting a separate curve to the repeated measurements from every laboratory.")
    assert not blocks(text)[0].reason
    assert scan(text, Fake()).summary["eligible"] == word_count(text)


def test_magnitude_example_and_override():
    for text in [SENSOR, SENSOR.replace("|", "")]:
        assert scan(text, Fake()).summary["eligible"] == 30
        assert scan(text, Fake(), overrides={1: False}).summary["excluded"] == 30
        assert scan(text, Fake(), overrides={1: True}).summary["eligible"] == 30


@pytest.mark.parametrize("table", ["| Group | Mean | Units |\n|:---|----:|---|\n| A | 2 | mm |",
                                  "Group | Value\n--- | ---:\nA | 17",
                                  "Group\tMean\tUnits\nA\t3\tmm", "Dose\tMean\nLow\t3",
                                  "| Group | Mean |", "left | middle | right | units"])
def test_exclude_tables_but_not_surrounding_prose(table):
    text = SENSOR + "\n" + table + "\n" + SENSOR
    items = blocks(text)
    assert items[0].reason == items[-1].reason == ""
    assert all(row.reason == "Possible table" for row in items[1:-1])
    result = scan(text, Fake())
    assert result.summary["eligible"] == 60
    assert result.summary["excluded"] == word_count(table)


def test_structural_reason_and_explicit_inclusion():
    text = "| " + SENSOR + " | observations |"
    assert blocks(text, {0: "DOCX table"})[0].reason == "DOCX table"
    assert not scan(text, Fake()).summary["eligible"]
    assert scan(text, Fake(), overrides={1: True}).summary["eligible"] == 31
