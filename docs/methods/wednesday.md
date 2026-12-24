# Method card: the Ramadan roster

| | |
| --- | --- |
| **Answers** | How many visitors to expect in each week around Ramadan, and how many counters keep the wait short |
| **Code** | [`sql/12_counters.sql`](../../sql/12_counters.sql), [`week/wednesday.py`](../../week/wednesday.py), [`site/src/lib/queue.ts`](../../site/src/lib/queue.ts) |
| **Data** | First driving licences per day, Ministry of Interior of Qatar (data.gov.qa, CC BY 4.0), January 2005 to February 2025: 1,095,976 licences |

## Steps

1. Mark each day as open or closed. Holidays and days with almost no licences are closed.
2. Find Ramadan in every year with the Umm al-Qura calendar.
3. Divide each open day by a normal day of the same season, so growth over twenty years does not blur the picture.
4. Average by week, counted from the first and the last day of Ramadan, over 18 years. The two pandemic years are left out.
5. Put that shape on the expected dates of 2027.
6. Turn visitors into counters with the Erlang C formula and the open hours of the office.

## How it was tested

Twelve past Ramadans were planned six weeks ahead with only the years before. Three plans compete: last year's roster, the same number every week, and this one. A second public counter, property contracts at the Ministry of Justice, shows the same dip.

## What it assumes

* Licences follow the same rhythm as visitors of a service centre. This is the largest assumption here. One Ramadan of real tickets should replace it.
* Visitors arrive at random and wait in one queue. If they come in waves, for example right after prayer, the wait is longer than the formula says.
* Offices open five hours a day in Ramadan and seven otherwise.

## Where it is weak

* A single week varies a lot between years. Plan for the average and keep people on call.
* The file ends in February 2025. A new online service since then would not show.
* The start of Ramadan can differ by a day from the calendar.
