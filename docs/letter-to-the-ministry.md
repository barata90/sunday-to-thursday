# Letter to the Ministry of Justice

*A draft. It has not been sent.*

---

To the open data team, Ministry of Justice, State of Qatar

**Subject: 22 weeks are missing from the Weekly Real Estate Sales Bulletin on data.gov.qa**

Dear colleagues,

Thank you for publishing the property register as open data. I have used it for a study of land prices, and it answers questions that few countries in the region can answer in public.

While I compared the open file with your monthly bulletins, I found weeks without a single sale that were not holidays. Your bulletins for the same months count more sales, so the sales exist and only the file lacks them. For October 2025, for example, the file has 43 sales and your bulletin reports 571.

The missing weeks begin on these Sundays:

* 2020: 1 November
* 2021: 25 April, 19 September, 3 October, 17 October, 26 December
* 2025: 19 January, 5 October, 12 October, 19 October, 26 October, 9 November, 16 November
* 2026: 4 January, 11 January, 18 January, 1 February, 8 February, 21 June, 13 September, 25 October, 1 November

Four smaller points could help other users of the file:

1. **Two columns.** In 53 sales, nearly all of them registered from 9 to 12 March 2026, two columns have changed places. The price per square metre stands under "number of shares", and the number of shares (2,400) stands under "share value".
2. **Shares.** When only a share of a property is sold, the column "property value" shows the whole property and "share value" shows what was paid. A short note in the description would prevent wrong totals. Your weekly release counts the whole value and your monthly bulletin counts what was paid, so the two cannot be added up in the same way.
3. **Labels.** Since the middle of 2025 most villas are filed under "House". A note about the change would help people who follow one label over time.
4. **Dates.** 1,043 rows have no registration date.

I would be glad to send the queries behind these findings, and to check the file again after an update.

With kind regards,

Barata Amrin

---

The list comes from the table `CLEAN.REGISTER_WEEKS`. The file was read on 24 December 2026. The query is in [`sql/claims.sql`](../sql/claims.sql) under `missing_weeks`.
