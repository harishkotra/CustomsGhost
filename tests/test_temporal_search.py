from datetime import date

from customsghost.temporal import applicability
from customsghost.temporal_search import date_strength, date_windows, interleave_rankings


def test_relative_month_and_explicit_historical_target():
    assert date_windows("What happened three months later, following the August 2015 order?") == (
        (date(2015, 11, 1), date(2015, 11, 30)),
    )
    assert date_windows("What happened two and a half years later than 2021-08-29?") == (
        (date(2024, 2, 29), date(2024, 2, 29)),
    )
    assert date_windows("What happened one and a half months later than 2024-01-31?") == (
        (date(2024, 3, 15), date(2024, 3, 15)),
    )
    assert date_windows("In 2015 and 2018", "2016-02-29") == (
        (date(2016, 2, 29), date(2016, 2, 29)),
    )


def test_archival_proximity_does_not_establish_effective_date():
    when = date(2017, 6, 1)
    windows = ((when, when),)
    row = {"effective_date": None, "archive_date": "2017-06-01"}
    assert date_strength(row, windows) > date_strength({**row, "archive_date": "2016-06-01"}, windows)
    assert applicability(row, when) == "effective date unknown"


def test_event_coverage_and_clause_deduplication():
    def row(key):
        return {"source": {"id": key}}

    rankings = [[row("a"), row("b"), row("c")], [row("b"), row("d")]]
    assert [item["source"]["id"] for item in interleave_rankings(rankings)] == ["a", "b", "d", "c"]
