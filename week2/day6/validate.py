"""Run the eight GX checks and generate the Day 6 report and scorecard."""
import argparse
from hashlib import sha1
from html import escape
from pathlib import Path

import great_expectations as gx
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
import yaml

ROOT = Path(__file__).resolve().parent
contract = yaml.safe_load((ROOT / "data_contract.yaml").read_text())
columns = [field["name"] for field in contract["schema"]["columns"]]
delivery = contract["delivery"]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("csv", nargs="?", type=Path, default=ROOT / contract["source"]["artifact"])
args = parser.parse_args()
source_bytes = args.csv.read_bytes()
blob = sha1(f"blob {len(source_bytes)}\0".encode() + source_bytes).hexdigest()
if blob != contract["source"]["git_blob_sha"]:
    raise ValueError("Use the exact Day 4 baseline pinned in the contract.")
baseline = pd.read_csv(args.csv, dtype={"date": "object", "frequency": "object"})
corrupted = baseline.copy()
corrupted.loc[8, "GOOG"] = np.nan
corrupted.loc[10, "date"] = corrupted.loc[9, "date"]
corrupted.loc[12, "AAPL"] = -1.0

expect = gx.expectations
rules = [
    ("Ordered schema", expect.ExpectTableColumnsToMatchOrderedList(column_list=columns)),
    ("Snapshot row count", expect.ExpectTableRowCountToEqual(value=delivery["expected_rows"])),
    ("GOOG present", expect.ExpectColumnValuesToNotBeNull(column="GOOG")),
    ("Date unique", expect.ExpectColumnValuesToBeUnique(column="date")),
    ("Date format", expect.ExpectColumnValuesToMatchRegex(column="date", regex=r"^\d{4}-\d{2}-\d{2}$")),
    ("AAPL positive", expect.ExpectColumnValuesToBeBetween(column="AAPL", min_value=0, strict_min=True)),
    ("AMZN positive", expect.ExpectColumnValuesToBeBetween(column="AMZN", min_value=0, strict_min=True)),
    ("Weekly label", expect.ExpectColumnValuesToBeInSet(column="frequency", value_set=["weekly"])),
]
context = gx.get_context(mode="ephemeral")
source = context.data_sources.add_pandas(name="weekly_stocks")
asset = source.add_dataframe_asset(name="stock_snapshot")
batch = asset.add_batch_definition_whole_dataframe("all_rows")
suite = context.suites.add(gx.ExpectationSuite(name="weekly_stock_contract"))
for _, rule in rules:
    suite.add_expectation(rule)
definition = context.validation_definitions.add(
    gx.ValidationDefinition(name="weekly_stock_checks", data=batch, suite=suite)
)
clean_result = definition.run(batch_parameters={"dataframe": baseline}, result_format="SUMMARY")
bad_result = definition.run(batch_parameters={"dataframe": corrupted}, result_format="SUMMARY")
expected_failures = {"GOOG present", "Date unique", "AAPL positive"}
failed = {name for (name, _), result in zip(rules, bad_result.results) if not result.success}
assert clean_result.success and len(clean_result.results) == len(bad_result.results) == 8
assert failed == expected_failures
assert all(not result.exception_info.get("raised_exception", False)
           for run in (clean_result, bad_result) for result in run.results)

dates = pd.to_datetime(baseline["date"], format="%Y-%m-%d", errors="coerce")
grid = pd.date_range(delivery["first_date"], delivery["last_date"], freq="7D")
coverage = dates.isin(grid).sum()
step_count = dates.diff().iloc[1:].eq(pd.Timedelta(days=7)).sum()
values = baseline[["GOOG", "AAPL", "AMZN"]].apply(pd.to_numeric, errors="coerce")
positive = int((np.isfinite(values) & values.gt(0)).sum().sum())
present = int(baseline.notna().sum().sum())
distinct_dates = baseline["date"].nunique()
assert present == baseline.size and distinct_dates == len(baseline)
assert dates.tolist() == grid.tolist() and positive == values.size

rows = []
for (name, rule), clean, bad in zip(rules, clean_result.results, bad_result.results):
    count = bad.result.get("unexpected_count", "")
    rows.append(f"<tr><th scope='row'>{escape(name)}</th><td>{type(rule).__name__}</td>"
                f"<td>{'Pass' if clean.success else 'Fail'}</td>"
                f"<td class=\"{'pass' if bad.success else 'fail'}\">{'Pass' if bad.success else 'Fail'}</td>"
                f"<td>{count}</td></tr>")
html = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Day 6 validation report</title><style>
body{{font:16px/1.55 system-ui,sans-serif;max-width:1020px;margin:48px auto;padding:0 20px;color:#192936}}
h1{{line-height:1.1}}table{{width:100%;border-collapse:collapse}} td,th{{padding:9px;text-align:left;border-bottom:1px solid #d8e1e8;overflow-wrap:anywhere}}
thead{{background:#eff5f7}}.pass{{color:#0a6651}}.fail{{color:#991b1b;font-weight:700}}
</style>
<main><p>CYNARIS · WEEK 2 · DAY 6</p><h1>Weekly stock snapshot validation</h1>
<p>Great Expectations {gx.__version__} · {len(baseline)} rows in each batch · Baseline 8/8 passed · Injected batch 5/8 passed</p>
<p>The baseline is the versioned Week 2 Day 4 CSV. Its Git blob is <code>{blob}</code>.</p>
<table><thead><tr><th scope="col">Check</th><th scope="col">GX expectation</th><th scope="col">Baseline</th><th scope="col">Injected</th><th scope="col">Unexpected rows</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>Injected changes were a missing GOOG value on {baseline.loc[8,"date"]}, a repeated date replacing {baseline.loc[10,"date"]}, and AAPL set to −1 on {baseline.loc[12,"date"]}. The uniqueness check flags both occurrences of the repeated date.</p>
<p><strong>Release decision.</strong> Baseline accepted for the historical dashboard. The deliberately corrupted batch is rejected.</p>
<p>Rerun with <code>python validate.py</code> and the bundled <code>baseline.csv</code>. See the contract and scorecard for separate historical coverage and provenance checks.</p></main></html>
"""
(ROOT / "validation_report.html").write_text(html, encoding="utf-8")

styles = getSampleStyleSheet()
label = styles["Heading3"]
body = styles["BodyText"]
cell = lambda value: Paragraph(value, body)
evidence = [
    ("Completeness", "100% measured", f"{present}/{baseline.size} required cells populated."),
    ("Accuracy", "Unknown; proxy 100%", f"{positive}/{values.size} stock values are positive and finite. Independent market values were unavailable; Day 4 includes imputations and a cap."),
    ("Consistency", "100% measured", f"{step_count}/{len(baseline)-1} adjacent intervals are seven days and all frequency labels read weekly."),
    ("Timeliness", "N/A; coverage 100%", f"Static archive with {coverage}/{len(grid)} expected observation weeks. No delivery timestamps or freshness SLA."),
    ("Uniqueness", "100% measured", f"{distinct_dates}/{len(baseline)} distinct date keys."),
    ("Validity", "100% measured", f"All {len(baseline)} dates parse; schema matches and the index values and cadence labels meet their declared domains."),
]
table = Table([[cell("<b>Dimension</b>"), cell("<b>Baseline score</b>"), cell("<b>Evidence and limits</b>")]]
              + [[cell(v) for v in item] for item in evidence], colWidths=[88, 112, 300])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E4EFF3")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F8FA")]),
    ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
doc = SimpleDocTemplate(str(ROOT / "quality_scorecard.pdf"), leftMargin=42, rightMargin=42, topMargin=42, bottomMargin=42)
doc.build([
    Paragraph("CYNARIS  /  WEEK 2  /  DAY 6", label),
    Paragraph("Data quality scorecard", styles["Title"]),
    cell("Weekly stock index snapshot for the BI dashboard. The 105 records span 2018-01-01 through 2019-12-30."),
    Spacer(1, 10), table, Spacer(1, 12),
    Paragraph("Release decision", label),
    cell("Publish the versioned baseline. GX passed 8/8 checks. The three injected defects failed their expected checks, so the test batch is quarantined."),
    Paragraph("Improvements", label),
    cell("1. Reconcile original values with an independent market source and carry per-cell imputation and capping flags into the BI layer."),
    cell("2. Keep the checksum and date range in the release manifest. Add an arrival timestamp and freshness SLA if the dashboard moves to a live feed."),
    cell("3. Reject failed batches and alert the producer before replacing the accepted dashboard snapshot."),
    Paragraph("PII review", label),
    cell("All five columns are non-personal. Market dates, company indices and cadence require no masking. Reject new identifier fields by default. If a future private table requires joins, tokenise keys and restrict the mapping."),
])
print("GX baseline 8/8, injected batch 5/8; caught:", ", ".join(sorted(failed)))
