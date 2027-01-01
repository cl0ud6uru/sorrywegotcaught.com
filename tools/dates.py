"""The archive uses Eastern calendar days, not elapsed 24-hour periods."""
from datetime import date, datetime
from zoneinfo import ZoneInfo


def archive_order(cases):
    """Newest printed date first, then permanent file number for ties."""
    def key(c):
        if 'apologyDate' in c:
            day = date.fromisoformat(c['apologyDate'])
        elif len(c['date'].split()) == 3:
            day = datetime.strptime(c['date'], '%d %b %Y').date()
        else:
            # Month-only clippings follow exact days. Use the end of a range.
            month = datetime.strptime(c['date'].split('–')[-1], '%b %Y')
            return -month.year, -month.month, 0, c['number']
        return -day.year, -day.month, -day.day, 0 if c.get('firstOnSameDay') else 1, c['number']
    return sorted(cases, key=key)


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
