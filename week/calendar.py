"""One row per day, with both calendars that matter in Doha.

Hijri dates follow Umm al-Qura. The day on which Ramadan really starts depends on the moon and can differ by one day.
"""

from datetime import date

import pandas as pd
from hijridate import Gregorian

FIRST, LAST = date(2005, 1, 1), date(2027, 12, 31)


def sports_day(day: date) -> bool:
    """National Sport Day is the second Tuesday of February, since 2012."""
    return day.year >= 2012 and day.month == 2 and day.weekday() == 1 and 8 <= day.day <= 14


def calendar(first: date = FIRST, last: date = LAST) -> pd.DataFrame:
    rows = []
    for stamp in pd.date_range(first, last):
        day = stamp.date()
        hijri = Gregorian(day.year, day.month, day.day).to_hijri()
        rows.append(
            {
                "day": day,
                "hijri_year": hijri.year,
                "hijri_month": hijri.month,
                "hijri_day": hijri.day,
                "is_work_day": day.weekday() not in (4, 5),  # the weekend is Friday and Saturday
                "is_ramadan": hijri.month == 9,
                # 1 to 4 Shawwal, and 9 to 13 Dhu al-Hijjah: the days on which offices are closed every year
                "is_eid": (hijri.month == 10 and hijri.day <= 4) or (hijri.month == 12 and 9 <= hijri.day <= 13),
                "is_national_day": day.month == 12 and day.day == 18,
                "is_sports_day": sports_day(day),
            }
        )
    return pd.DataFrame(rows)
