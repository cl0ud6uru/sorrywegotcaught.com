"""The archive uses Eastern calendar days, not elapsed 24-hour periods."""
from datetime import date, datetime
from zoneinfo import ZoneInfo


def newest(cases):
    # Original older clippings sometimes give only the month. Do not invent a day.
    dates = []
    for c in cases:
        if 'backtrack' in c['tags']:
            continue
        if 'apologyDate' in c:
            dates.append(date.fromisoformat(c['apologyDate']))
        elif len(c['date'].split()) == 3:
            dates.append(datetime.strptime(c['date'], '%d %b %Y').date())
    return max(dates)


def elapsed(day):
    return max(0, (datetime.now(ZoneInfo('America/New_York')).date() - day).days)
