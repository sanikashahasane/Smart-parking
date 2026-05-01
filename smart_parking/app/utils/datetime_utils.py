from datetime import timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def to_ist(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(IST)


def format_ist(dt):
    ist_dt = to_ist(dt)
    if ist_dt is None:
        return "-"
    return ist_dt.strftime("%d-%m-%Y %H:%M:%S")

