"""Writes excel/week.xlsx: the five answers for people who work in Excel. Every result in it is a live formula.

python -m excel.build        needs LibreOffice, which works out the results that a preview shows
"""

import json
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from week.build import analyse
from week.monday import customers, sample_size
from week.paths import SITE_DATA, SITE_PUBLIC
from week.tuesday import Comparables, Settings
from week.warehouse import Warehouse, connect

from .results import fill

OUT = Path(__file__).with_name("week.xlsx")
MAROON, YELLOW, BAND, LINE = "8A1538", "FFFF00", "F6EDF0", "D9D9D9"
QAR, GBP, USD = '"QAR "#,##0', '"£"#,##0', '"$"#,##0.00'
DAY = "d mmm yyyy"
P_VALUE = '[<0.0001]"below 0.0001";0.0000'


def font(**more) -> Font:
    return Font(name="Arial", size=more.pop("size", 11), **more)


def put(ws: Worksheet, cell: str, value, fmt: str | None = None, kind: str = "plain", wrap: bool = False):
    c = ws[cell]
    c.value = value
    c.font = {
        "plain": font(),
        "bold": font(bold=True),
        "title": font(bold=True, size=18),
        "input": font(color="0000FF"),
        "soft": font(color="595959"),
        "answer": font(bold=True, size=14, color=MAROON),
    }[kind]
    if kind == "input":
        c.fill = PatternFill("solid", start_color=YELLOW)
        c.border = Border(*[Side(style="thin", color="BFBFBF")] * 4)
    if fmt:
        c.number_format = fmt
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    elif kind == "soft" and not cell.startswith("A"):
        c.alignment = Alignment(indent=1)
    return c


def head(ws: Worksheet, row: int, names: list[str], first: int = 1) -> None:
    for i, name in enumerate(names):
        c = ws.cell(row, first + i, name)
        c.font, c.fill = font(bold=True, color="FFFFFF"), PatternFill("solid", start_color=MAROON)
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if i == 0 else "center")


def title(ws: Worksheet, text: str, about: str) -> None:
    put(ws, "A1", text, kind="title")
    put(ws, "A2", about, kind="soft")
    ws.sheet_view.showGridLines = False


def widths(ws: Worksheet, *sizes: float) -> None:
    for i, size in enumerate(sizes, 1):
        ws.column_dimensions[letter(i)].width = size


def as_day(value) -> date:
    return pd.Timestamp(value).date()


# ---------------------------------------------------------------- Sunday


def customer_sheet(book: Workbook, warehouse: Warehouse, sunday: dict) -> int:
    ws = book.create_sheet("Customers")
    title(
        ws,
        "The customers on one Sunday",
        f"What was known on the morning of {as_day(sunday['last_sunday']):%-d %B %Y}. Columns K to S are formulas. The weights in row 5 were learned from the Sundays before.",
    )
    people = warehouse.frame(
        f"""
        SELECT F.*, H.FAVOURITE FROM MART.SUNDAY_FEATURES AS F
        LEFT JOIN MART.SUNDAY_HABITS AS H ON H.SUNDAY = F.SUNDAY AND H.CUSTOMER_ID = F.CUSTOMER_ID
        WHERE F.SUNDAY = '{sunday["last_sunday"]}'::DATE ORDER BY F.CUSTOMER_ID
        """
    )
    weights = {w["input"]: w["weight"] for w in sunday["weights"]}
    put(ws, "A4", "Constant", kind="bold")
    put(ws, "B4", weights["constant"], "0.0000")
    put(ws, "A5", "Weight of the season", kind="bold")
    put(ws, "B5", weights["season"], "0.0000")
    put(ws, "D4", "Season, last year's level (log of sales)", kind="bold")
    put(ws, "G4", sunday["season_today"], "0.0000")
    put(ws, "I5", "Weights", kind="bold")
    for column, name in zip("KLMNOP", ("lateness", "log_orders", "log_gap", "log_silence", "pace", "unevenness"), strict=True):
        put(ws, f"{column}5", weights[name], "0.0000")
    head(
        ws, 7,
        ["Customer", "Country", "Orders in a year", "Last order", "Usual gap, days", "Spread of the gap", "Silent for, days", "Sales in the last 90 days", "Usual 90-day sales", "Orders most often",
         "Lateness", "Orders (log)", "Gap (log)", "Silence (log)", "Pace", "Unevenness", "Chance to stop", "Sales at risk", "Call number"],
    )  # fmt: skip
    first, last = 8, 7 + len(people)
    for r, p in enumerate(people.itertuples(), first):
        row = [
            int(p.customer_id),
            p.country,
            int(p.orders),
            as_day(p.last_order),
            p.usual_gap,
            p.gap_spread,
            int(p.silence),
            p.sales_90,
            p.usual_90,
            (p.favourite or "").capitalize(),
        ]
        row += [
            f"=LN(1+G{r}/MAX(E{r},1))",
            f"=LN(C{r})",
            f"=LN(1+E{r})",
            f"=LN(1+G{r})",
            f"=MAX(-6,MIN(3,LN((H{r}+1)/(I{r}+1))))",
            f"=MIN(4,F{r}/MAX(E{r},1))",
            f"=1/(1+EXP(-($B$4+$B$5*$G$4+SUMPRODUCT($K$5:$P$5,K{r}:P{r}))))",
            f"=IF(G{r}>=E{r},Q{r}*I{r},0)",
            f'=IF(R{r}>0,RANK(R{r},$R${first}:$R${last}),"")',
        ]
        ws.append(row) if r == ws.max_row + 1 else [ws.cell(r, i, v) for i, v in enumerate(row, 1)]
    formats = {4: DAY, 5: "0", 6: "0", 8: GBP, 9: GBP, 17: "0%", 18: GBP} | dict.fromkeys(range(11, 17), "0.00")
    plain = font()
    for row in ws.iter_rows(min_row=first, max_row=last):
        for c in row:
            c.font = plain
            if c.column in formats:
                c.number_format = formats[c.column]
    widths(ws, 21, 18, 11, 14, 11, 11, 11, 14, 14, 36, 10, 10, 10, 10, 10, 12, 11, 13, 10)
    ws.freeze_panes = "B8"
    ws.row_dimensions[7].height = 34
    ws.auto_filter.ref = f"A7:S{last}"
    return last


def call_sheet(book: Workbook, sunday: dict, last: int) -> None:
    ws = book.create_sheet("Call list", 0)
    title(
        ws,
        "Which fifty customers do we call?",
        f"The list for Sunday {as_day(sunday['last_sunday']):%-d %B %Y}. Change the yellow cells to see whether the calls pay for themselves.",
    )
    rows = [
        ("Cost of one call, pounds", 15, GBP, "input", "Assumption. Use your own."),
        ("Gross margin on sales", 0.3, "0%", "input", "Assumption. Use your own."),
        ("Of the customers who would stop, a call keeps", 0.1, "0%", "input", "Not known. The test on the site would tell."),
        ("Usual 90-day sales at risk on this list", "=SUM(H15:H64)", GBP, "plain", "Chance to stop times usual sales, added up."),
        ("Margin saved by the calls", "=B7*B6*B5", GBP, "plain", ""),
        ("Cost of the calls", "=B4*COUNT(A15:A64)", GBP, "plain", ""),
        ("Result", "=B8-B9", '"£"#,##0;[Red]-"£"#,##0', "answer", ""),
        ("The calls pay if they keep at least", "=B9/(B7*B5)", "0.0%", "answer", "of the customers who would stop"),
    ]
    for r, (label, value, fmt, kind, note) in enumerate(rows, 4):
        put(ws, f"A{r}", label, kind="bold")
        put(ws, f"B{r}", value, fmt, kind)
        put(ws, f"C{r}", note, kind="soft")
    head(
        ws, 14, ["Call", "Customer", "Country", "Orders every, days", "Silent for, days", "Usual 90-day sales", "Chance to stop", "Sales at risk", "Start with"]
    )
    for i in range(50):
        r = 15 + i
        put(ws, f"A{r}", i + 1).alignment = Alignment(horizontal="left")
        for column, source, fmt in (
            ("B", "A", "0"),
            ("C", "B", None),
            ("D", "E", "0"),
            ("E", "G", "0"),
            ("F", "I", GBP),
            ("G", "Q", "0%"),
            ("H", "R", GBP),
            ("I", "J", None),
        ):
            c = put(ws, f"{column}{r}", f"=INDEX(Customers!${source}$8:${source}${last},MATCH($A{r},Customers!$S$8:$S${last},0))", fmt)
            c.alignment = Alignment(horizontal="left", indent=1) if column in "CI" else Alignment(horizontal="right")
        if i % 2:
            for column in "ABCDEFGHI":
                ws[f"{column}{r}"].fill = PatternFill("solid", start_color=BAND)
    widths(ws, 45, 16, 18, 13, 13, 14, 11, 13, 40)
    ws.row_dimensions[14].height = 34
    ws.freeze_panes = "A15"


# ---------------------------------------------------------------- Monday


def email_sheet(book: Workbook, people: pd.DataFrame) -> None:
    ws = book.create_sheet("Email test")
    title(ws, "Did the email work?", "Type the counts of your own test into the yellow cells. The numbers you see are from a real test on 64,000 shoppers.")
    groups = people.groupby("email").agg(n=("visited", "size"), visits=("visited", "sum"), mean=("spend", "mean"), sd=("spend", "std"))
    none, mens, womens = (groups.loc[g] for g in ("No email", "Men's email", "Women's email"))

    put(ws, "A4", "Did more people visit?", kind="bold")
    head(ws, 5, ["", "Without the email", "With the email"])
    for r, (label, a, b) in enumerate((("People", none.n, mens.n), ("Of these, visited", none.visits, mens.visits)), 6):
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", int(a), "#,##0", "input")
        put(ws, f"C{r}", int(b), "#,##0", "input")
    lines = [
        ("Share", "=B7/B6", "=C7/C6", "0.0%"),
        ("Change, in points", None, "=(C8-B8)*100", "0.0"),
        ("Lowest likely change (95%)", None, "=(C8-B8-NORMSINV(0.975)*SQRT(B8*(1-B8)/B6+C8*(1-C8)/C6))*100", "0.0"),
        ("Highest likely change (95%)", None, "=(C8-B8+NORMSINV(0.975)*SQRT(B8*(1-B8)/B6+C8*(1-C8)/C6))*100", "0.0"),
        ("p-value", None, "=2*(1-NORMSDIST(ABS(C8-B8)/SQRT((B7+C7)/(B6+C6)*(1-(B7+C7)/(B6+C6))*(1/B6+1/C6))))", P_VALUE),
    ]
    for r, (label, b, c, fmt) in enumerate(lines, 8):
        put(ws, f"A{r}", label)
        if b:
            put(ws, f"B{r}", b, fmt)
        put(ws, f"C{r}", c, fmt)
    put(ws, "A13", "In words", kind="bold")
    put(
        ws,
        "B13",
        '=IF(C10>0,"The email brought more visits.",IF(C11<0,"The email kept people away.","This test cannot tell. Do not call it a win or a failure."))',
        kind="answer",
    )
    put(ws, "A14", "Was the split fair?", kind="bold")
    put(
        ws,
        "B14",
        '=IF(2*(1-NORMSDIST(ABS(B6-C6)/SQRT(B6+C6)))<0.001,"No. The groups differ in size more than chance allows. Find out why first.","Yes, for groups that were meant to be equal.")',
    )

    put(ws, "A17", "Did they spend more? (Welch test)", kind="bold")
    head(ws, 18, ["", "Without the email", "Men's email", "Women's email"])
    for r, (label, key, fmt) in enumerate((("People", "n", "#,##0"), ("Average spend, dollars", "mean", USD), ("Standard deviation", "sd", USD)), 19):
        put(ws, f"A{r}", label)
        for column, g in (("B", none), ("C", mens), ("D", womens)):
            put(ws, f"{column}{r}", float(g[key]), fmt, "input")
    for column in "CD":
        error = f"SQRT($B$21^2/$B$19+{column}21^2/{column}19)"
        df = f"($B$21^2/$B$19+{column}21^2/{column}19)^2/(($B$21^2/$B$19)^2/($B$19-1)+({column}21^2/{column}19)^2/({column}19-1))"
        put(ws, f"{column}22", f"=({column}20-$B$20)*1000", '"$"#,##0', "answer")
        put(ws, f"{column}23", f"=({column}20-$B$20-TINV(0.05,{df})*{error})*1000", '"$"#,##0')
        put(ws, f"{column}24", f"=({column}20-$B$20+TINV(0.05,{df})*{error})*1000", '"$"#,##0')
        put(ws, f"{column}25", f"=TDIST(ABS({column}20-$B$20)/{error},{df},2)", P_VALUE)
    for r, label in enumerate(("Extra sales per 1,000 people", "Lowest likely (95%)", "Highest likely (95%)", "p-value"), 22):
        put(ws, f"A{r}", label, kind="bold" if r == 22 else "plain")

    put(ws, "A28", "How large does the next test have to be?", kind="bold")
    plan = [
        ("Share today", 0.48, "0.0%", "input"),
        ("Smallest change worth noticing, in points", -10, "0.0", "input"),
        ("Chance to notice it", 0.8, "0%", "input"),
        ("People per week in the test", 50, "#,##0", "input"),
        ("People in each group", "=ROUNDUP((NORMSINV(0.975)+NORMSINV(B31))^2*(B29*(1-B29)+(B29+B30/100)*(1-B29-B30/100))/(B30/100)^2,0)", "#,##0", "answer"),
        ("Weeks", "=ROUNDUP(2*B33/B32,0)", "0", "answer"),
    ]
    for r, (label, value, fmt, kind) in enumerate(plan, 29):
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", value, fmt, kind)
    put(ws, "C33", "Fix the end date before you start, and read the result only then.", kind="soft")
    widths(ws, 44, 22, 18, 18)


# ---------------------------------------------------------------- Tuesday


def deals_sheet(book: Workbook, prices: pd.DataFrame, look_back: dict[str, int]) -> tuple[int, int]:
    ws = book.create_sheet("Deals")
    title(
        ws,
        "The newest real sales of each district",
        "Ministry of Justice of Qatar, open register. Up to 80 sales of houses and 40 of land per district, newest first.",
    )
    head(ws, 4, ["Key", "District", "Kind", "Registered on", "Size, m2", "QAR per m2", "", "Districts"])
    parts = []
    for (district, kind), part in prices[prices["kind"].isin(["Land", "House"])].groupby(["district", "kind"]):
        if len(part) >= 8:
            parts.append(part.tail(look_back[kind]).iloc[::-1].assign(key=f"{district}|{kind}"))
    deals = pd.concat(parts)
    plain = font()
    for r, d in enumerate(deals.itertuples(), 5):
        for i, value in enumerate((d.key, d.district, d.kind, d.registered_on.date(), float(d.area_m2), float(d.qar_per_m2)), 1):
            c = ws.cell(r, i, value)
            c.font = plain
        ws.cell(r, 4).number_format, ws.cell(r, 5).number_format, ws.cell(r, 6).number_format = DAY, "#,##0", "#,##0"
    districts = sorted(deals["district"].unique())
    for r, name in enumerate(districts, 5):
        ws.cell(r, 8, name).font = plain
    widths(ws, 34, 28, 10, 15, 12, 13, 4, 28)
    ws.freeze_panes = "A5"
    return 4 + len(deals), 4 + len(districts)


def price_sheet(book: Workbook, tuesday: dict, today: date, last: int, districts: int) -> None:
    ws = book.create_sheet("Fair price")
    title(ws, "Is this a fair price?", "Choose a district and a kind, type the size and the price, and compare with the real sales below.")
    inputs = [
        ("District", "Al Wukair", None),
        ("Kind (Land or House)", "Land", None),
        ("Size, square metres", 600, "#,##0"),
        ("Price asked, QAR", 1_600_000, "#,##0"),
    ]
    for r, (label, value, fmt) in enumerate(inputs, 4):
        put(ws, f"A{r}", label, kind="bold")
        put(ws, f"B{r}", value, fmt, "input")
    for cell, source in (("B4", f"Deals!$H$5:$H${districts}"), ("B5", '"Land,House"')):
        rule = DataValidation(
            type="list", formula1=source, allow_blank=False, showErrorMessage=True, errorTitle="Not in the list", error="Please choose from the list."
        )
        ws.add_data_validation(rule)
        rule.add(cell)
    head(ws, 4, ["How the method is set", "Land", "House"], 5)
    kinds = {k["kind"]: k for k in tuesday["kinds"]}
    settings = [
        ("Effect of size on the price", "size", "0.00"),
        ("Days until a sale counts a third", "memory", "0"),
        ("Tolerance for another size", "likeness", "0.00"),
        ("Range, low end", "low", "0%"),
        ("Range, high end", "high", "0%"),
        ("Typical miss", "typical_miss", "0%"),
    ]
    for r, (label, key, fmt) in enumerate(settings, 5):
        put(ws, f"E{r}", label)
        put(ws, f"F{r}", kinds["Land"][key], fmt)
        put(ws, f"G{r}", kinds["House"][key], fmt)
    put(ws, "E11", "Counted from")
    put(ws, "F11", today, DAY)
    put(ws, "E12", "Learned from sales until November 2025 and tried on the year after.", kind="soft")

    pick = lambda row: f'IF($B$5="Land",$F${row},$G${row})'  # noqa: E731
    put(ws, "A9", "Earlier sales found", kind="bold")
    put(ws, "B9", f'=COUNTIF(Deals!$A$5:$A${last},$B$4&"|"&$B$5)', "0")
    put(ws, "A10", "Fair price per square metre", kind="bold")
    put(ws, "B10", '=IF(B9=0,"no sales",_xlfn.MINIFS(E18:E97,G18:G97,">="&SUM(F18:F97)/2))', QAR, "answer")
    put(ws, "A11", "Range, eight of ten sales", kind="bold")
    put(ws, "B11", f'=IF(B9=0,"",B10*(1+{pick(8)}))', QAR)
    put(ws, "C11", f'=IF(B9=0,"",B10*(1+{pick(9)}))', QAR)
    put(ws, "A12", "Fair price for this size", kind="bold")
    put(ws, "B12", '=IF(B9=0,"",B10*B6)', QAR, "answer")
    put(ws, "A13", "Price asked per square metre", kind="bold")
    put(ws, "B13", "=B7/B6", QAR)
    put(ws, "A14", "In words", kind="bold")
    put(
        ws,
        "B14",
        '=IF(B9=0,"There are too few sales of this kind here. Ask a valuer.",IF(B13>C11,"Above the range. Ask the seller why.",IF(B13<B11,"Below the range. Ask what is wrong with it, or why the hurry.",IF(ABS(B13/B10-1)<0.05,"Very close to what others paid.",IF(B13>B10,"Inside the range, "&TEXT(B13/B10-1,"0%")&" above the middle.","Inside the range, "&TEXT(1-B13/B10,"0%")&" below the middle.")))))',
        kind="answer",
    )

    head(ws, 17, ["Sale", "Registered on", "Size, m2", "QAR per m2", "Moved to this size", "Weight", "Weights up to this price"])
    for i in range(80):
        r = 18 + i
        at = f'MATCH($B$4&"|"&$B$5,Deals!$A$5:$A${last},0)+$A{r}-1'
        put(ws, f"A{r}", f'=IF({i + 1}>$B$9,"",{i + 1})').alignment = Alignment(horizontal="left")
        put(ws, f"B{r}", f'=IF($A{r}>$B$9,"",INDEX(Deals!$D$5:$D${last},{at}))', DAY)
        put(ws, f"C{r}", f'=IF($A{r}>$B$9,"",INDEX(Deals!$E$5:$E${last},{at}))', "#,##0")
        put(ws, f"D{r}", f'=IF($A{r}>$B$9,"",INDEX(Deals!$F$5:$F${last},{at}))', "#,##0")
        put(ws, f"E{r}", f'=IF($A{r}>$B$9,"",D{r}*EXP({pick(5)}*(LN($B$6)-LN(C{r}))))', "#,##0")
        put(ws, f"F{r}", f'=IF($A{r}>$B$9,"",EXP(-($F$11-B{r})/{pick(6)}-0.5*((LN($B$6)-LN(C{r}))/{pick(7)})^2)+0.000000001)', "0.000")
        put(ws, f"G{r}", f'=IF($A{r}>$B$9,"",SUMIF($E$18:$E$97,"<="&E{r},$F$18:$F$97))', "0.000")
    widths(ws, 32, 18, 18, 14, 34, 12, 14)
    ws.row_dimensions[17].height = 34


# ---------------------------------------------------------------- Wednesday


def roster_sheets(book: Workbook, wednesday: dict) -> None:
    ws, queue = book.create_sheet("Ramadan roster"), book.create_sheet("Queue")
    title(
        ws,
        "How many people at the counter?",
        "The weeks around Ramadan 2027. The shape comes from twenty years of driving licences in Qatar. Compare it with your own ticket machine first.",
    )
    inputs = [
        ("Visitors on a normal day", 600, "#,##0"),
        ("Minutes per visitor", 8, "0.0"),
        ("Open hours on a normal day", 7, "0.0"),
        ("Open hours in Ramadan", 5, "0.0"),
        ("Average wait you accept, minutes", 10, "0.0"),
    ]
    for r, (label, value, fmt) in enumerate(inputs, 4):
        put(ws, f"A{r}", label, kind="bold")
        put(ws, f"B{r}", value, fmt, "input")
    put(ws, "A10", "Counters on a normal day", kind="bold")
    put(ws, "B10", '=1+COUNTIF(Queue!C4:BJ4,">"&B8)+COUNTBLANK(Queue!C4:BJ4)', "0", "answer")
    head(
        ws,
        13,
        [
            "Week",
            "From",
            "To",
            "Share of a normal day",
            "Visitors a day",
            "Open hours",
            "Visitors an hour",
            "Counters needed",
            "Wait with the usual counters, minutes",
        ],
    )
    title(
        queue,
        "Average wait in minutes, for 1 to 60 counters",
        "Erlang C, for visitors who arrive at random and join one queue. An empty cell means that the queue would never end.",
    )
    head(queue, 3, ["Week", "Counters that would be busy", *range(1, 61)])
    put(queue, "A4", "a normal day")
    put(queue, "B4", "='Ramadan roster'!B4/'Ramadan roster'!B6*'Ramadan roster'!B5/60", "0.0")
    for i, week in enumerate(wednesday["weeks"]):
        r, q = 14 + i, 5 + i
        put(ws, f"A{r}", week["week"][0].upper() + week["week"][1:])
        put(ws, f"B{r}", as_day(week["first_day"]), DAY)
        put(ws, f"C{r}", as_day(week["last_day"]), DAY)
        put(ws, f"D{r}", week["load"], "0%")
        put(ws, f"E{r}", f"=$B$4*D{r}", "#,##0")
        put(ws, f"F{r}", "=$B$7" if week["week"].startswith("Ramadan") else "=$B$6", "0.0")
        put(ws, f"G{r}", f"=E{r}/F{r}", "0")
        put(ws, f"H{r}", f'=1+COUNTIF(Queue!C{q}:BJ{q},">"&$B$8)+COUNTBLANK(Queue!C{q}:BJ{q})', "0", "bold")
        put(ws, f"I{r}", f'=IF(INDEX(Queue!C{q}:BJ{q},$B$10)="","never ends",INDEX(Queue!C{q}:BJ{q},$B$10))', "0")
        ws[f"I{r}"].alignment = Alignment(horizontal="right")
        put(queue, f"A{q}", f"='Ramadan roster'!A{r}")
        put(queue, f"B{q}", f"='Ramadan roster'!G{r}*'Ramadan roster'!$B$5/60", "0.0")
        if week["week"].startswith("Ramadan"):
            for column in "ABCDEFGHI":
                ws[f"{column}{r}"].fill = PatternFill("solid", start_color=BAND)
    plain = font()
    for q in range(4, 5 + len(wednesday["weeks"])):
        for n in range(1, 61):
            c = letter(n + 2)
            all_busy = f"POISSON({c}$3,$B{q},FALSE)*{c}$3/({c}$3-$B{q})"
            cell = queue[f"{c}{q}"]
            cell.value = f"=IF({c}$3<=$B{q},\"\",{all_busy}/(POISSON({c}$3-1,$B{q},TRUE)+{all_busy})*'Ramadan roster'!$B$5/({c}$3-$B{q}))"
            cell.font, cell.number_format = plain, "0.0"
    put(ws, "A31", "The table looks for up to 60 counters. If a week shows 61, the office needs more than that.", kind="soft")
    widths(ws, 36, 14, 14, 13, 12, 10, 12, 12, 20)
    ws.row_dimensions[13].height = 48
    widths(queue, 24, 14, *[7] * 60)
    queue.row_dimensions[3].height = 34
    queue.freeze_panes = "C4"


# ---------------------------------------------------------------- Thursday


def market_sheet(book: Workbook, thursday: dict) -> dict[str, int]:
    ws = book.create_sheet("Market")
    title(
        ws, "Is the market up or down?", "Every property sale in the open register of the Ministry of Justice of Qatar. Months with missing days are too low."
    )
    head(ws, 4, ["Month", "Properties", "Paid, QAR", "Whole value, QAR", "Counted but never paid", "Working days missing from the file"])
    rows = {}
    for r, m in enumerate(thursday["months"], 5):
        rows[m["month"]] = r
        put(ws, f"A{r}", as_day(m["month"]), "mmm yyyy")
        put(ws, f"B{r}", int(m["properties"]), "#,##0")
        put(ws, f"C{r}", int(m["paid_qar"]), "#,##0")
        put(ws, f"D{r}", int(m["whole_qar"]), "#,##0")
        put(ws, f"E{r}", f"=D{r}-C{r}", "#,##0")
        put(ws, f"F{r}", int(m["missing_days"] or 0), "0;-0;-")
        if m["missing_days"]:
            for column in "ABCDEF":
                ws[f"{column}{r}"].fill = PatternFill("solid", start_color=BAND)
    rows["last"] = 4 + len(thursday["months"])

    head(ws, 4, ["Quarter", "Like for like, 2024 is 100", "Average price, 2024 is 100", "Average price, QAR per m2"], 8)
    index = thursday["index"]
    rows["index_last"] = 4 + len(index)
    in_2024 = [i for i, q in enumerate(index, 5) if q["quarter"].startswith("2024")]
    for r, q in enumerate(index, 5):
        d = as_day(q["quarter"])
        put(ws, f"H{r}", f"Q{(d.month + 2) // 3} {d.year}")
        put(ws, f"I{r}", q["index"], "0.0")
        put(ws, f"J{r}", f"=100*K{r}/AVERAGE($K${in_2024[0]}:$K${in_2024[-1]})", "0.0")
        put(ws, f"K{r}", q["average_price"], "#,##0")
    chart = LineChart()
    chart.title, chart.height, chart.width = "Price of empty land, 2024 is 100", 9, 22
    chart.add_data(Reference(ws, min_col=9, max_col=10, min_row=4, max_row=rows["index_last"]), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=8, min_row=5, max_row=rows["index_last"]))
    chart.y_axis.scaling.min, chart.y_axis.number_format = 80, "0"
    chart.roundedCorners = chart.title.overlay = chart.legend.overlay = chart.x_axis.delete = chart.y_axis.delete = False
    chart.legend.position = "b"
    for series, color, width in zip(chart.series, (MAROON, "A6A6A6"), (34000, 24000), strict=True):
        series.graphicalProperties.line.solidFill, series.graphicalProperties.line.width, series.smooth = color, width, False
    ws.add_chart(chart, f"H{rows['index_last'] + 3}")

    top = rows["index_last"] + 24
    put(ws, f"H{top - 1}", "Official totals next to the open file", kind="bold")
    head(ws, top, ["Period", "Release", "Official, QAR", "From the file, QAR", "Difference", "In words"], 8)
    for r, o in enumerate(thursday["reconciliation"], top + 1):
        a, b = as_day(o["first_day"]), as_day(o["last_day"])
        put(ws, f"H{r}", f"{a:%b %Y}" if o["kind"] == "month" else f"{a:%-d %b} to {b:%-d %b %Y}")
        put(ws, f"I{r}", o["kind"])
        put(ws, f"J{r}", float(o["official_qar"]), "#,##0")
        put(ws, f"K{r}", float(o["paid_qar"] if o["kind"] == "month" else o["whole_qar"]), "#,##0")
        put(ws, f"L{r}", f"=K{r}/J{r}-1", "0.0%;-0.0%;0.0%")
        put(
            ws, f"M{r}", f'=IF(K{r}=J{r},"equal to the riyal",IF(ABS(L{r})<0.01,"equal after rounding",IF(L{r}<-0.05,"the file is short","close")))'
        ).alignment = Alignment(indent=1)
    rows["totals"] = (top + 1, top + len(thursday["reconciliation"]))
    rows["period"] = {("month" if o["kind"] == "month" else "week", o["first_day"]): top + 1 + i for i, o in enumerate(thursday["reconciliation"])}
    widths(ws, 12, 12, 18, 18, 18, 15, 4, 24, 14, 18, 18, 12, 22)
    ws.row_dimensions[4].height = 48
    ws.freeze_panes = "A5"
    return rows


# ---------------------------------------------------------------- Checks and the first page


def check_sheet(book: Workbook, results: dict, prices: pd.DataFrame, market: dict) -> int:
    ws = book.create_sheet("Checks")
    title(
        ws,
        "Do these formulas give the published numbers?",
        "The first number comes from a formula in this workbook, the second from the pipeline behind the site.",
    )
    head(ws, 4, ["Number", "In this workbook", "From the pipeline", "Verdict"])
    claims = {k: v["value"] for k, v in json.loads((SITE_DATA / "claims.json").read_text()).items()}
    calls = json.loads((SITE_PUBLIC / "calls.json").read_text())[results["sunday"]["last_sunday"]]
    c = Comparables(prices)
    land = next(k for k in results["tuesday"]["kinds"] if k["kind"] == "Land")
    s = Settings(land["look_back"], land["size"], land["memory"], land["likeness"])
    rows = c.near["Al Wukair", "Land"][-s.look_back :]
    age, other = (pd.Timestamp(c.prices["registered_on"].max()) - pd.Timestamp("2020-07-01")).days + 1 - c.day[rows], np.log(600) - c.area[rows]
    from week.stats import weighted_median

    fair = float(np.exp(weighted_median(c.price[rows] + s.size * other, np.exp(-age / s.memory - 0.5 * (other / s.likeness) ** 2) + 1e-9)))
    items = [
        ("First customer on the call list", "='Call list'!B15", calls[0]["customer_id"], "0"),
        ("Last customer on the call list", "='Call list'!B64", calls[-1]["customer_id"], "0"),
        ("Sales at risk on the list, pounds", "='Call list'!B7", sum(x["at_risk"] for x in calls), "#,##0"),
        ("Extra sales of the men's email per 1,000", "='Email test'!C22", claims["men_per_1000"], "0.00"),
        ("Extra sales of the women's email per 1,000", "='Email test'!D22", claims["women_per_1000"], "0.00"),
        ("Men's email, lowest likely", "='Email test'!C23/1000", claims["men_effect_low"], "0.0000"),
        ("Men's email, highest likely", "='Email test'!C24/1000", claims["men_effect_high"], "0.0000"),
        ("People per group for the call test", "='Email test'!B33", sample_size(0.48, -0.10), "0"),
        ("Fair price in Al Wukair, land, 600 m2", "='Fair price'!B10", fair, "#,##0.0"),
        ("Counted but never paid, months together, QAR", f"=SUM(Market!E5:E{market['last']})", sum(int(m["whole_qar"]) - int(m["paid_qar"]) for m in results["thursday"]["months"]), "#,##0"),
        ("July 2026, QAR", f"=Market!K{market['period']['month', '2026-07-01']}", claims["july_official"], "#,##0"),
        ("August 2026, QAR", f"=Market!K{market['period']['month', '2026-08-01']}", claims["august_official"], "#,##0"),
    ]  # fmt: skip
    for r, (label, formula, value, fmt) in enumerate(items, 5):
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", formula, fmt)
        put(ws, f"C{r}", value, fmt)
        put(ws, f"D{r}", f'=IF(ABS(B{r}-C{r})<=0.0005*MAX(1,ABS(C{r})),"the same","differs")', kind="bold").alignment = Alignment(indent=1)
    put(
        ws,
        f"A{6 + len(items)}",
        "The first nine lines hold for the values that the yellow cells had when you got the file. Change them, and the verdict changes too.",
        kind="soft",
    )
    widths(ws, 50, 22, 22, 14)
    return 4 + len(items)


def start_sheet(book: Workbook, checks: int) -> None:
    ws = book.create_sheet("Start", 0)
    title(ws, "The week in Excel", "Five questions from five teams, answered on real data. A work sample by Barata Amrin.")
    head(ws, 4, ["Sheet", "The question", "What you can change"])
    pages = [
        ("Call list", "Sunday, Commercial: which fifty customers do we call this week?", "Cost of a call, margin, and how many customers a call can keep"),
        ("Email test", "Monday, Product and marketing: did the email work, and how large must the next test be?", "The counts of both groups"),
        ("Fair price", "Tuesday, Finance: is this a fair price?", "District, kind, size and the price asked"),
        ("Ramadan roster", "Wednesday, Operations: how many people do we need in Ramadan?", "Visitors, minutes per visitor, open hours, acceptable wait"),
        ("Market", "Thursday, Leadership: is the market up or down?", "Nothing. Compare the months and the official totals"),
        ("Checks", "Do the formulas give the numbers on the site?", "Nothing"),
    ]
    for r, (sheet, question, change) in enumerate(pages, 5):
        c = put(ws, f"A{r}", sheet, kind="bold", wrap=True)
        c.hyperlink = f"#'{sheet}'!A1"
        c.font = font(bold=True, color=MAROON, underline="single")
        put(ws, f"B{r}", question, wrap=True)
        put(ws, f"C{r}", change, wrap=True)
        ws.row_dimensions[r].height = 32
    put(ws, "A13", "Yellow cell", kind="input")
    put(ws, "B13", "Type here. Everything else follows.")
    put(ws, "A14", "Customers, Deals, Queue", kind="bold")
    put(ws, "B14", "The data and the working behind the first pages. You do not have to open them.")
    put(ws, "A16", "Checks", kind="bold")
    put(
        ws,
        "B16",
        f'=IF(COUNTIF(Checks!D5:D{checks},"differs")=0,"All "&COUNTA(Checks!D5:D{checks})&" numbers agree with the site.",COUNTIF(Checks!D5:D{checks},"differs")&" numbers differ, because a yellow cell has changed or something is wrong.")',
        kind="answer",
    )
    put(ws, "A18", "Sources", kind="bold")
    sources = [
        "Property sales: Ministry of Justice of Qatar, data.gov.qa, CC BY 4.0. Version of December 2026.",
        "Driving licences: Ministry of Interior of Qatar, data.gov.qa, CC BY 4.0. Until February 2025.",
        "Customers: Online Retail II, Daqing Chen, UCI Machine Learning Repository, CC BY 4.0. A British wholesaler, 2009 to 2011.",
        "Email test: Kevin Hillstrom, MineThatData, 2008. An American clothing shop.",
    ]
    for r, line in enumerate(sources, 18):
        put(ws, f"B{r}", line)
    put(ws, "A23", "Not advice to buy or sell property. Nobody at these organisations has checked it.", kind="soft")
    widths(ws, 26, 92, 58)


def build(warehouse: Warehouse, results: dict) -> Workbook:
    book = Workbook()
    book.remove(book.active)
    people = customers(warehouse.frame("SELECT * FROM CLEAN.EMAIL_CELLS"))
    prices = warehouse.frame("SELECT * FROM CLEAN.PRICES ORDER BY REGISTERED_ON, PRICE_ID")
    prices["registered_on"] = pd.to_datetime(prices["registered_on"])
    last = customer_sheet(book, warehouse, results["sunday"])
    call_sheet(book, results["sunday"], last)
    email_sheet(book, people)
    look_back = {k["kind"]: k["look_back"] for k in results["tuesday"]["kinds"]}
    deals, districts = deals_sheet(book, prices, look_back)
    price_sheet(book, results["tuesday"], (prices["registered_on"].max() + pd.Timedelta(days=1)).date(), deals, districts)
    roster_sheets(book, results["wednesday"])
    market = market_sheet(book, results["thursday"])
    checks = check_sheet(book, results, prices, market)
    start_sheet(book, checks)
    order = ["Start", "Call list", "Email test", "Fair price", "Ramadan roster", "Market", "Checks", "Customers", "Deals", "Queue"]
    book._sheets = [book[name] for name in order]
    for name in order:
        ws = book[name]
        ws.sheet_properties.tabColor = MAROON if order.index(name) < 7 else "A6A6A6"
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    book.active = 0
    book.properties.creator, book.properties.title = "Barata Amrin", "Sunday to Thursday, the week in Excel"
    book.properties.created = book.properties.modified = datetime(2026, 12, 24)
    return book


def main() -> None:
    with connect("local") as warehouse:
        book = build(warehouse, analyse(warehouse, say=lambda _: None))
    book.save(OUT)
    print(f"{OUT.name}: {len(book.sheetnames)} sheets, {fill(OUT):,} formulas")


if __name__ == "__main__":
    main()
