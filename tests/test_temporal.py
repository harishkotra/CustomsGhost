from datetime import date

from customsghost.graph import extract_references
from customsghost.temporal import applicability, date_mentions, effective_date, instruments, query_date


def test_dates_and_relative_resolution():
    assert date_mentions("কার্যকর ২৯ মে, ২০২৪।")[0][2] == date(2024, 5, 29)
    assert not date_mentions("১৮ জ্যৈষ্ঠ, ১৪২৪ বঙ্গাব্দ")
    assert not date_mentions("2025-02-30")
    assert effective_date("The rule shall take effect on 29 May, 2024.") == "2024-05-29"
    assert effective_date("Circular dated 29 May, 2024.") is None
    assert query_date("What changed one year after 2024-02-29?")[0] == date(2025, 2, 28)
    assert query_date("What changed between 2022-01-01 and 2024-01-01?")[0] is None


def test_interval_bounds_and_unknown_dates():
    p = {"effective_date": "2024-01-01", "end_date": "2025-01-01"}
    assert applicability(p, date(2023, 12, 31)) == "not yet effective"
    assert "reached" in applicability(p, date(2024, 1, 1))
    assert applicability(p, date(2025, 1, 1)) == "explicit validity ended"
    assert applicability({"effective_date": None}, date(2020, 1, 1)) == "effective date unknown"


def test_source_relationship_scope_and_identifiers():
    assert instruments("এস.আর.ও. নং ১২৮-আইন/২০১৭ and S.R.O. 135-AIN/2012") == ["sro:128/2017", "sro:135/2012"]
    full = "Notification S.R.O. 135-AIN/2012 is hereby repealed."
    assert list(extract_references(full, "sro:128/2017")) == [
        ("REPEALS", "sro:135/2012", "instrument", full)
    ]
    partial = "Clause 2 of Notification SRO 135-AIN/2012 is hereby repealed."
    assert list(extract_references(partial, None))[0][2] == "unresolved or partial"
    replace = "In SRO 128-AIN/2017, section 3 is substituted."
    assert list(extract_references(replace, None))[0][:3] == (
        "REPLACES", "sro:128/2017", "partial or unresolved",
    )
    ambiguous = "SRO 128-AIN/2017 and SRO 135-AIN/2012 are amended."
    assert [rel[0] for rel in extract_references(ambiguous, None)] == ["REFERENCES", "REFERENCES"]
