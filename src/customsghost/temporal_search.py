"""Temporal evidence routing from public query text and corpus provenance."""
import calendar
import re
from datetime import date, timedelta

from .temporal import DIGITS, MONTH_EXPR, MONTHS, date_mentions

MONTH_YEAR = re.compile(rf"\b({MONTH_EXPR})[ ,]+((?:19|20)\d{{2}})\b", re.I)
NUMBER_WORDS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve".split(), range(13)
))
OFFSET = re.compile(
    r"\b(?P<number>\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
    r"(?P<half> and a half)? (?P<unit>days?|weeks?|months?|years?) "
    r"(?P<direction>later|earlier|after|before)\b", re.I,
)
YEAR_ONLY = re.compile(r"(?<![\d/-])(?:19|20)\d{2}(?![\d/-])")


def shift(day, months):
    year, month = divmod(day.year * 12 + day.month - 1 + months, 12)
    month += 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def date_windows(text, explicit=None):
    """Return inclusive evidence target windows. Approximate dates remain windows."""
    if explicit:
        day = date.fromisoformat(explicit)
        return ((day, day),)
    text = text.translate(DIGITS)
    exact = date_mentions(text)
    spans = [(start, end, day, day) for start, end, day in exact]
    for match in MONTH_YEAR.finditer(text):
        if any(start <= match.start() < end for start, end, _, _ in spans):
            continue
        month, year = MONTHS[match[1].lower()], int(match[2])
        spans.append((match.start(), match.end(), date(year, month, 1),
                      date(year, month, calendar.monthrange(year, month)[1])))
    for match in YEAR_ONLY.finditer(text):
        if any(start <= match.start() < end for start, end, _, _ in spans):
            continue
        year = int(match[0])
        spans.append((match.start(), match.end(), date(year, 1, 1), date(year, 12, 31)))
    offset = OFFSET.search(text)
    if offset and len(spans) == 1:
        _, _, start, end = spans[0]
        if (end - start).days <= 31:
            value, half, unit, direction = offset.groups()
            amount = int(value) if value.isdigit() else NUMBER_WORDS[value.lower()]
            sign = -1 if direction.lower() in ("earlier", "before") else 1
            if unit.lower().startswith(("year", "month")):
                is_year = unit.lower().startswith("year")
                months = amount * (12 if is_year else 1) + (6 if half and is_year else 0)
                start, end = shift(start, sign * months), shift(end, sign * months)
                if half and not is_year:
                    start += timedelta(days=sign * 15)
                    end += timedelta(days=sign * 15)
            else:
                is_week = unit.lower().startswith("week")
                days = amount * (7 if is_week else 1)
                extra = 3 if half and is_week else 0
                start += timedelta(days=sign * (days + extra))
                end += timedelta(days=sign * (days + extra))
            slack = 45 if re.search(r"\b(roughly|approximately|about|around)\b", text, re.I) else 0
            return ((start - timedelta(days=slack), end + timedelta(days=slack)),)
    return tuple(dict.fromkeys((start, end) for _, _, start, end in sorted(spans)))


def date_strength(row, windows):
    """Score proximity as retrieval relevance, without changing legal validity."""
    if not windows:
        return 0.0
    candidates = []
    for field, weight in (("effective_date", 1.0), ("publication_date", 1.0),
                          ("issuance_date", 1.0), ("ocr_identifier_date", 0.8),
                          ("archive_date", 0.55)):
        if not row.get(field):
            continue
        day = date.fromisoformat(row[field])
        for start, end in windows:
            distance = max((start - day).days, (day - end).days, 0)
            precision = 0.45 if (end - start).days >= 365 else 1.0
            candidates.append(weight * precision / (1 + distance / 30))
    return max(candidates, default=0.0)


def interleave_rankings(rankings):
    """Give each event an evidence slot before filling deeper ranks."""
    seen = set()
    for rank in range(max(map(len, rankings), default=0)):
        for ranking in rankings:
            if rank < len(ranking):
                item = ranking[rank]
                source = item["source"]["id"]
                if source not in seen:
                    seen.add(source)
                    yield item
