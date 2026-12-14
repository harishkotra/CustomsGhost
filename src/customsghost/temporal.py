"""Conservative Gregorian date and explicit statutory reference recognition."""
import calendar
import re
from datetime import date, timedelta

DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if i}
MONTHS.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if i})
MONTHS.update(dict(zip(
    "জানুয়ারি ফেব্রুয়ারি মার্চ এপ্রিল মে জুন জুলাই আগস্ট সেপ্টেম্বর অক্টোবর নভেম্বর ডিসেম্বর".split(), range(1, 13),
)))
MONTHS.update({"জানুয়ারি": 1, "ফেব্রুয়ারি": 2, "সেপ্টেম্বরে": 9})
MONTH_EXPR = "|".join(sorted(MONTHS, key=len, reverse=True))
DAY = r"(\d{1,2})(?:st|nd|rd|th|ই|রা|শে|লা)?"
YEAR = r"((?:19|20)\d{2})"
YMD = re.compile(r"(?<!\d)((?:19|20)\d{2})[-/](\d{1,2})[-/](\d{1,2})(?!\d)")
COMPACT = re.compile(r"(?<!\d)((?:19|20)\d{2})(\d{2})(\d{2})(?!\d)")
DMY = re.compile(rf"(?<![\w.]){DAY}\s+({MONTH_EXPR})\s*,?\s*{YEAR}(?!\d)", re.I)
MDY = re.compile(rf"(?<!\w)({MONTH_EXPR})\s+{DAY}\s*,?\s*{YEAR}(?!\d)", re.I)
INSTRUMENT = re.compile(
    r"(?:(?:S\s*\.?\s*R\s*\.?\s*O\s*\.?|এস\s*\.?\s*আর\s*\.?\s*ও\s*\.?)\s*"
    r"(?:no\.?|নং|নম্বর)?\s*[-.:–—]*\s*)?"
    r"(?<!\d)(\d{1,4})\s*[-/–—_ ]\s*(?:AIN|LAW|আইন|এআইএন)\s*[-/–—_ ]\s*((?:19|20)\d{2})(?!\d)",
    re.I,
)
NATIVE_NUMBER = re.compile(
    r"(?:S\s*\.?\s*R\s*\.?\s*O\s*\.?|এস\s*\.?\s*আর\s*\.?\s*ও\s*\.?)\s*"
    r"(?:no\.?|নং|নম্বর)?\s*[-.:–—]*\s*(\d{1,4})/(\d{4})(?!\d)", re.I,
)
EFFECTIVE = re.compile(
    r"shall (?:come into force|take effect|be effective)|comes into force|effective (?:from|on)|"
    r"কার্যকর (?:হইবে|হবে|হইল)|বলবৎ (?:হইবে|হবে)|কার্যকরতা", re.I,
)
END = re.compile(r"shall (?:remain in force|continue to apply) until|valid (?:through|until)|পর্যন্ত বলবৎ", re.I)


def checked(year, month, day):
    try:
        return date(int(year), int(month), int(day))
    except ValueError:
        return None


def date_mentions(value, compact=False):
    text = value.translate(DIGITS)
    found = []
    patterns = [YMD, DMY, MDY]
    if compact:
        patterns.append(COMPACT)
    for pattern in patterns:
        for match in pattern.finditer(text):
            a, b, c = match.groups()
            if pattern == DMY:
                parsed = checked(c, MONTHS[b.lower()], a)
            elif pattern == MDY:
                parsed = checked(c, MONTHS[a.lower()], b)
            else:
                parsed = checked(a, b, c)
            if parsed:
                found.append((match.start(), match.end(), parsed))
    return sorted(set(found))


def instrument_mentions(value):
    text = value.translate(DIGITS)
    return sorted({(m.start(), m.end(), f"sro:{int(m[1])}/{m[2]}")
                   for pattern in (INSTRUMENT, NATIVE_NUMBER) for m in pattern.finditer(text)})


def instruments(value):
    return list(dict.fromkeys(item[2] for item in instrument_mentions(value)))


def effective_date(text):
    # Match within one sentence/line. A nearby date in another clause is not a commencement date.
    for line in re.split(r"[।\n]|(?<=[\w)])[.!?]\s+(?=[A-Z])", text):
        if EFFECTIVE.search(line):
            dates = {x[2] for x in date_mentions(line)}
            if len(dates) == 1:
                return dates.pop().isoformat()
    return None


def query_date(text, explicit=None):
    if explicit:
        return date.fromisoformat(explicit), "requested"
    mentions = date_mentions(text)
    exact = {x[2] for x in mentions}
    year_refs = set(re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", text.translate(DIGITS)))
    offsets = {name: i for i, name in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve".split()
    )}
    match = re.search(
        r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+"
        r"(days?|months?|years?)\s+(after|before|later|earlier)\b", text, re.I,
    )
    if len(exact) == 1 and match:
        value, unit, direction = (part.lower() for part in match.groups())
        anchor = next(iter(exact))
        delta = offsets.get(value, int(value) if value.isdigit() else 0)
        if direction in ("before", "earlier"):
            delta = -delta
        if unit.startswith("day"):
            resolved = anchor + timedelta(days=delta)
        else:
            months = anchor.year * 12 + anchor.month - 1 + delta * (12 if unit.startswith("year") else 1)
            year, month = divmod(months, 12)
            resolved = date(year, month + 1, min(anchor.day, calendar.monthrange(year, month + 1)[1]))
        return resolved, "relative from one explicit Gregorian anchor"
    if len(exact) == 1 and len(year_refs) == 1 and re.search(
        r"\b(as of|on|dated|issued|arrived|effective|date)\b", text, re.I,
    ):
        return next(iter(exact)), "single dated reference"
    return None, "unresolved"


def applicability(record, when):
    if when is None:
        return "date unresolved"
    cutoff = when.isoformat()
    if record["effective_date"] and record["effective_date"] > cutoff:
        return "not yet effective"
    if record.get("end_date") and cutoff >= record["end_date"]:
        return "explicit validity ended"
    if record["effective_date"]:
        return "explicit commencement reached; continued validity unresolved"
    return "effective date unknown"
