# Build the segment profile twice, with the same formula sheets:
#   excel/Inclusion_Segment_Profile_full.xlsx  respondent columns + formulas (gitignored, stays local)
#   excel/Inclusion_Segment_Profile.xlsx       weighted aggregates only (committed)
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
seg = pd.read_csv(DATA / "sql_01_segments.csv")
gaps = pd.read_csv(DATA / "sql_02_gaps.csv")
resp = pd.read_csv(DATA / "clean_respondents.csv")

BOLD, TITLE = Font(bold=True), Font(bold=True, size=14)
HEAD, INPUT = PatternFill("solid", fgColor="D9E1F2"), PatternFill("solid", fgColor="FFF2CC")
CLEAR = PatternFill(fill_type="solid", bgColor="C6E0B4")  # conditional formats use bgColor
MAYBE = PatternFill(fill_type="solid", bgColor="FFE699")
PCT, WHOLE = "0.0", "#,##0"

# respondent sheet columns used by the full workbook
COLS = {"wgt": "A", "is_female": "B", "is_rural": "C", "poorest_40": "D", "income_quintile": "E",
        "age_band": "F", "education": "G", "in_workforce": "H", "account_type": "I"}
N = len(resp) + 1  # last data row


def rng(col):
    return f"Data_Respondents!${COLS[col]}$2:${COLS[col]}${N}"


def cond(col, op, value):
    shown = f'"{value}"' if isinstance(value, str) else value
    return f"({rng(col)}{op}{shown})"


ALL = f"({rng('wgt')}>0)"
# Excel condition for each segment, same definitions as sql/01_segments.sql
SEGMENT_COND = {"all adults": ALL, "women": cond("is_female", "=", 1), "men": cond("is_female", "=", 0),
                "rural": cond("is_rural", "=", 1), "urban": cond("is_rural", "=", 0),
                "poorest 40%": cond("poorest_40", "=", 1), "richer 60%": cond("poorest_40", "=", 0),
                "in workforce": cond("in_workforce", "=", 1), "out of workforce": cond("in_workforce", "=", 0),
                "primary or less": cond("education", "=", "primary or less"),
                "secondary or more": cond("education", "=", "secondary or more")}
SEGMENT_COND.update({f"Q{q}": cond("income_quintile", "=", q) for q in range(1, 6)})
SEGMENT_COND.update({b: cond("age_band", "=", b) for b in ["15-24", "25-34", "35-49", "50+"]})
PAIR_COND = {"women vs men": (SEGMENT_COND["women"], SEGMENT_COND["men"]),
             "rural vs urban": (SEGMENT_COND["rural"], SEGMENT_COND["urban"]),
             "poorest 40% vs richer 60%": (SEGMENT_COND["poorest 40%"], SEGMENT_COND["richer 60%"]),
             "age 15-24 vs 25 and over": (cond("age_band", "=", "15-24"), cond("age_band", "<>", "15-24")),
             "primary or less vs secondary or more": (SEGMENT_COND["primary or less"], SEGMENT_COND["secondary or more"]),
             "out of workforce vs in workforce": (SEGMENT_COND["out of workforce"], SEGMENT_COND["in workforce"])}
assert set(seg.segment) == set(SEGMENT_COND) and set(gaps.pair) == set(PAIR_COND)


def sheet(wb, name, title, header, widths, note=None):
    ws = wb.create_sheet(name)
    ws["A1"], ws["A1"].font = title, TITLE
    if note:
        ws["A2"] = note
    for col, (text, width) in enumerate(zip(header, widths), 1):
        cell = ws.cell(4, col, text)
        cell.font, cell.fill = BOLD, HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = width
    ws.freeze_panes = "A5"
    return ws


def stats_from_data(condition):
    """Formulas for n, effective n and the three account shares, straight from the respondent sheet."""
    w, t = rng("wgt"), rng("account_type")
    den = f"SUMPRODUCT({condition}*{w})"
    share = lambda test: f'=100*SUMPRODUCT({condition}*{test}*{w})/{den}'
    return [f"=SUMPRODUCT(--{condition})", f"={den}^2/SUMPRODUCT({condition}*{w}^2)",
            share(f'({t}<>"no account")'), share(f'({t}="financial institution")'),
            share(f'({t}="mobile money only")'), share(f'({t}="no account")')]


def wilson(p, ne, side):
    """Wilson 95% interval bound, in %, from a share p in % and an effective n."""
    q = f"({p}/100)"
    centre = f"({q}+1.96^2/(2*{ne}))/(1+1.96^2/{ne})"
    half = f"1.96*SQRT({q}*(1-{q})/{ne}+1.96^2/(4*{ne}^2))/(1+1.96^2/{ne})"
    return f"=100*({centre}{'-' if side == 'low' else '+'}{half})"


def build(full):
    wb = Workbook()
    wb.remove(wb.active)

    if full:  # respondent columns, only in the local file
        ws = wb.create_sheet("Data_Respondents")
        ws.append(list(COLS))
        for rec in resp[list(COLS)].itertuples(index=False):
            ws.append([None if pd.isna(v) else v for v in rec])
        for letter in COLS.values():
            ws.column_dimensions[letter].width = 16

    # ---------- Segment profile ----------
    prof = wb.create_sheet("Segment profile")
    # ---------- Gap table ----------
    gt = sheet(wb, "Gap table", "Account gaps between pairs of groups",
               ["Pair (group A vs group B)", "n A", "n B", "Effective n A", "Effective n B", "A: % with account",
                "B: % with account", "Gap, points (B minus A)", "Rank", "Std. error", "95% low", "95% high",
                "z", "p-value", "Clear gap?"],
               [37, 7, 7, 11, 11, 11, 11, 13, 7, 9, 9, 9, 8, 9, 22],
               "Positive gap = group A is behind. Test: two proportions on effective n, assuming A and B do not overlap.")
    last_gap = 4 + len(gaps)
    for r, rec in enumerate(gaps.itertuples(index=False), 5):
        gt.cell(r, 1, rec.pair)
        if full:
            ca, cb = PAIR_COND[rec.pair]
            a, b = stats_from_data(ca), stats_from_data(cb)
            values = [a[0], b[0], a[1], b[1], a[2], b[2]]
        else:
            values = [rec.n_a, rec.n_b, rec.n_eff_a, rec.n_eff_b, rec.pct_account_a, rec.pct_account_b]
        for col, v in enumerate(values, 2):
            gt.cell(r, col, v)
        gt.cell(r, 8, f"=G{r}-F{r}")
        gt.cell(r, 9, f"=SUMPRODUCT(--(ABS($H$5:$H${last_gap})>ABS(H{r})))+1")
        gt.cell(r, 10, f"=100*SQRT((F{r}/100)*(1-F{r}/100)/D{r}+(G{r}/100)*(1-G{r}/100)/E{r})")
        gt.cell(r, 11, f"=H{r}-1.96*J{r}")
        gt.cell(r, 12, f"=H{r}+1.96*J{r}")
        gt.cell(r, 13, f"=H{r}/J{r}")
        gt.cell(r, 14, f"=2*(1-NORMSDIST(ABS(M{r})))")
        gt.cell(r, 15, f'=IF(N{r}<0.0083,"yes (after 6 tests)",IF(N{r}<0.05,"maybe (p below 0.05)","no"))')
        for col, fmt in [(4, PCT), (5, PCT), (6, PCT), (7, PCT), (8, PCT), (10, "0.00"), (11, PCT), (12, PCT),
                         (13, "0.00"), (14, "0.000")]:
            gt.cell(r, col).number_format = fmt
    gt.conditional_formatting.add(f"H5:H{last_gap}", DataBarRule(start_type="num", start_value=0, end_type="max",
                                                                 color="2A78D6"))
    gt.conditional_formatting.add(f"N5:N{last_gap}", CellIsRule(operator="lessThan", formula=["0.0083"], fill=CLEAR))
    gt.conditional_formatting.add(f"N5:N{last_gap}", CellIsRule(operator="between", formula=["0.0083", "0.05"], fill=MAYBE))
    gt["A12"] = "Bonferroni level for 6 tests: 0.05 / 6 = 0.0083. Green = below it, yellow = below 0.05 only."

    # ---------- Segments ----------
    sg = sheet(wb, "Segments", "Account type by segment (weighted)",
               ["Dimension", "Segment", "n", "Effective n", "% any account", "% financial institution",
                "% mobile money only", "% no account", "Gap vs all adults, points", "95% low", "95% high"],
               [16, 18, 7, 11, 12, 14, 14, 11, 14, 9, 9],
               "95% interval: Wilson on effective n, so approximate. A segment under 30 people shows no share.")
    last_seg = 4 + len(seg)
    all_row = 5 + list(seg.segment).index("all adults")
    for r, rec in enumerate(seg.itertuples(index=False), 5):
        sg.cell(r, 1, rec.dimension)
        sg.cell(r, 2, rec.segment)
        if full:
            values = stats_from_data(SEGMENT_COND[rec.segment])
        else:
            values = [rec.n, rec.n_eff, rec.pct_account, rec.pct_fin_inst, rec.pct_mobile_only, rec.pct_no_account]
        for col, v in enumerate(values, 3):
            sg.cell(r, col, v)
        sg.cell(r, 9, f"=E{r}-$E${all_row}")
        sg.cell(r, 10, wilson(f"E{r}", f"D{r}", "low"))
        sg.cell(r, 11, wilson(f"E{r}", f"D{r}", "high"))
        for col in range(4, 12):
            sg.cell(r, col).number_format = PCT
    sg.conditional_formatting.add(f"E5:E{last_seg}", ColorScaleRule(start_type="min", start_color="F8CBAD",
                                                                    end_type="max", end_color="9DC3E6"))

    # ---------- Segment profile (filled now that Segments exists) ----------
    prof["A1"], prof["A1"].font = "Compare two segments", TITLE
    prof["A2"] = "Pick a segment in each yellow cell. Shares are weighted. Effective n is used for the intervals and the test."
    for col, text in enumerate(["Measure", "Segment A", "Segment B", "Difference (B minus A)"], 1):
        cell = prof.cell(4, col, text)
        cell.font, cell.fill = BOLD, HEAD
    prof.cell(5, 1, "Pick a segment").font = BOLD
    for col, default in [(2, "women"), (3, "men")]:
        cell = prof.cell(5, col, default)
        cell.fill, cell.font = INPUT, BOLD
    pick = DataValidation(type="list", formula1=f"=Segments!$B$5:$B${last_seg}", allow_blank=False)
    prof.add_data_validation(pick)
    pick.add("B5:C5")

    seg_range = lambda col: f"Segments!${col}$5:${col}${last_seg}"
    look = lambda col, who: f"_xlfn.XLOOKUP({who}$5,{seg_range('B')},{seg_range(col)})"
    measures = [("Group", "A", None), ("Respondents (n)", "C", WHOLE), ("Effective n", "D", PCT),
                ("% with any account", "E", PCT), ("% financial institution account", "F", PCT),
                ("% mobile money only", "G", PCT), ("% no account", "H", PCT),
                ("Gap vs all adults, points", "I", PCT)]
    for r, (label, col, fmt) in enumerate(measures, 6):
        prof.cell(r, 1, label)
        for c, who in [(2, "B"), (3, "C")]:
            if col in "EFGH":  # shares: "too few" under 30 people
                prof.cell(r, c, f'=IF({look("C", who)}<30,"too few",{look(col, who)})')
            else:
                prof.cell(r, c, f"={look(col, who)}")
            if fmt:
                prof.cell(r, c).number_format = fmt
        if col in "EFGHI":
            prof.cell(r, 4, f'=IFERROR(C{r}-B{r},"-")').number_format = PCT
    prof.cell(14, 1, "95% interval, any account")
    for c, who in [(2, "B"), (3, "C")]:
        lo, hi = look("J", who), look("K", who)
        prof.cell(14, c, f'=IF({look("C", who)}<30,"too few",TEXT({lo},"0.0")&" to "&TEXT({hi},"0.0"))')
    prof.cell(16, 1, "Is the difference more than chance?").font = BOLD
    prof.cell(17, 1, "Std. error of difference, points")
    prof.cell(17, 4, '=IFERROR(100*SQRT((B9/100)*(1-B9/100)/B8+(C9/100)*(1-C9/100)/C8),"-")').number_format = "0.00"
    prof.cell(18, 1, "z")
    prof.cell(18, 4, '=IFERROR(D9/D17,"-")').number_format = "0.00"
    prof.cell(19, 1, "p-value")
    prof.cell(19, 4, '=IFERROR(2*(1-NORMSDIST(ABS(D18))),"-")').number_format = "0.000"
    prof.cell(20, 1, "Verdict")
    prof.cell(20, 4, '=IF(B5=C5,"same segment",IF(NOT(ISNUMBER(D19)),"cannot test",'
                     'IF(D19<0.05,"clearly different (p < 0.05)","not clearly different")))')
    prof["A22"] = "The test assumes A and B are separate groups (for example women and men). If they overlap, treat it as rough."
    prof.column_dimensions["A"].width = 38
    for letter in "BCD":
        prof.column_dimensions[letter].width = 24
    prof.column_dimensions["D"].width = 30
    for row in range(6, 21):
        for col in (2, 3, 4):
            prof.cell(row, col).alignment = Alignment(horizontal="right")

    # ---------- Target sizing ----------
    ts = wb.create_sheet("Target sizing")
    ts["A1"], ts["A1"].font = "Rough sizing of a target segment", TITLE
    ts["A2"] = "Rough estimate: it applies this survey's share to the number you enter. It is not a market forecast."
    inputs = [("Target segment (pick)", "women"), ("Adults in the segment (example value, replace with yours)", 100000)]
    for r, (label, default) in enumerate(inputs, 4):
        ts.cell(r, 1, label).font = BOLD
        cell = ts.cell(r, 2, default)
        cell.fill, cell.font = INPUT, BOLD
    ts["B5"].number_format = WHOLE
    pick2 = DataValidation(type="list", formula1=f"=Segments!$B$5:$B${last_seg}", allow_blank=False)
    ts.add_data_validation(pick2)
    pick2.add("B4")
    count = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0")
    ts.add_data_validation(count)
    count.add("B5")
    for col, text in enumerate(["Estimate", "Low", "Best guess", "High"], 1):
        cell = ts.cell(7, col, text)
        cell.font, cell.fill = BOLD, HEAD
    look2 = lambda col: f"_xlfn.XLOOKUP($B$4,{seg_range('B')},{seg_range(col)})"
    ts["A8"] = "Adults with no account"
    ts["B8"] = f"=B5*(100-{look2('K')})/100"
    ts["C8"] = f"=B5*{look2('H')}/100"
    ts["D8"] = f"=B5*(100-{look2('J')})/100"
    ts["A9"] = "Adults with a financial institution account"
    ts["C9"] = f"=B5*{look2('F')}/100"
    ts["A10"] = "Adults with mobile money only"
    ts["C10"] = f"=B5*{look2('G')}/100"
    ts["A11"] = "People in the survey behind this segment"
    ts["C11"] = f"={look2('C')}"
    for row in (8, 9, 10, 11):
        for col in (2, 3, 4):
            ts.cell(row, col).number_format = WHOLE
    ts["A13"] = ("The range comes from the 95% interval of the 'no account' share, which is approximate "
                 "(no cluster information in the file).")
    ts["A14"] = "It assumes the segment looks the same in the whole country as in a survey of 1,000 adults in early 2022."
    ts.column_dimensions["A"].width = 64
    for letter in "BCD":
        ts.column_dimensions[letter].width = 16

    # ---------- Notes ----------
    notes = wb.create_sheet("Notes")
    notes.column_dimensions["A"].width = 110
    for line in [
        "Source: Global Findex Database 2021, Bangladesh. World Bank Microdata Library, catalog 4615,",
        "https://microdata.worldbank.org/catalog/4615 (DOI 10.48529/qda7-6z97). Downloaded 2 December 2026.",
        "Citation: Demirguc-Kunt, Klapper, Singer and Ansar (2022), The Global Findex Database 2021.",
        "1,000 adults, face-to-face, 27 February to 30 March 2022. All shares are weighted with the survey weight.",
        "Account types: financial institution, mobile money only (no financial institution account), no account.",
        "Intervals use the effective sample size (design effect 1.27 from the weights) and are approximate: the file has no strata or cluster columns.",
        "This file holds the respondent columns used in the formulas: keep it local." if full else
        "This file holds weighted aggregates only (rounded to 0.1), so a p-value or a count can differ slightly from the unrounded notebook. The survey microdata is not redistributed.",
        "Cleaning and decisions: decision_log.md. Yellow cells are inputs.",
    ]:
        notes.append([line])
        notes.cell(notes.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")

    order = ["Segment profile", "Gap table", "Segments", "Target sizing", "Notes"] + (["Data_Respondents"] if full else [])
    wb._sheets = [wb[n] for n in order]
    wb.active = 0
    for ws in wb.worksheets:
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True

    name = "Inclusion_Segment_Profile_full.xlsx" if full else "Inclusion_Segment_Profile.xlsx"
    if not full:  # nothing at respondent level may sit in the committed workbook
        assert not any(n.startswith("Data_") for n in wb.sheetnames), wb.sheetnames
        assert max(ws.max_row for ws in wb.worksheets) < 60
        ids = set(resp.respondent_id.astype(str))
        found = [c.coordinate for ws in wb.worksheets for row in ws.iter_rows() for c in row
                 if isinstance(c.value, (int, float)) and str(int(c.value)) in ids and c.value > 99999]
        assert not found, found
    (ROOT / "excel").mkdir(exist_ok=True)
    wb.save(ROOT / "excel" / name)
    print("saved", name, "| sheets:", ", ".join(wb.sheetnames))


build(full=True)
build(full=False)
