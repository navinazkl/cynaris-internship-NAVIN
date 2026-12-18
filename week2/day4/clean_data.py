from pathlib import Path

import pandas as pd
import plotly.express as px

# Recreate the training copy without changing the original sample.
folder = Path(__file__).resolve().parent
source = px.data.stocks()[["date", "GOOG", "AAPL", "AMZN"]].copy()
raw = source.assign(frequency="weekly")
bad_spike_row = 40
raw.loc[8, "GOOG"] = None
raw.loc[22, "AMZN"] = None
raw.loc[33, "AAPL"] = None
raw.loc[9, "frequency"] = None
raw.loc[12, "frequency"] = " Weekly "
raw.loc[15, "frequency"] = "wekly"
raw.loc[bad_spike_row, "AAPL"] = 9.0
raw = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)

before_missing = raw.isnull().sum()
before_duplicates = raw.duplicated().sum()
before_bad_labels = raw["frequency"].dropna().ne("weekly").sum()

cleaned = raw.drop_duplicates().copy()
cleaned["date"] = pd.to_datetime(cleaned["date"], format="%Y-%m-%d", errors="raise")
cleaned = cleaned.sort_values("date").reset_index(drop=True)
assert cleaned["date"].is_unique
assert cleaned["date"].diff().dropna().eq(pd.Timedelta(days=7)).all()

cleaned["frequency"] = (
    cleaned["frequency"].str.strip().str.lower().replace({"wekly": "weekly"})
)
frequency_mode = cleaned["frequency"].mode().iloc[0]
cleaned["frequency"] = cleaned["frequency"].fillna(frequency_mode)

# Use IQR to flag extremes and check the verified spike against its source.
aapl = cleaned["AAPL"]
q1, q3 = aapl.quantile([0.25, 0.75])
iqr = q3 - q1
lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
aapl_flags = aapl.lt(lower) | aapl.gt(upper)
outlier_count = aapl_flags.sum()
spike_date = pd.Timestamp(source.loc[bad_spike_row, "date"])
spike = cleaned["date"].eq(spike_date) & aapl_flags
assert spike.sum() == 1
assert aapl.loc[spike].iloc[0] != source.loc[bad_spike_row, "AAPL"]
cleaned.loc[spike, "AAPL"] = aapl.loc[spike].clip(lower=lower, upper=upper)

# Fill one value per series to compare the methods on the same training copy.
goog_mean = cleaned["GOOG"].mean()
amzn_median = cleaned["AMZN"].median()
cleaned["GOOG"] = cleaned["GOOG"].fillna(goog_mean)
cleaned["AMZN"] = cleaned["AMZN"].fillna(amzn_median)
cleaned["AAPL"] = cleaned["AAPL"].ffill(limit=1)
aapl_fill = cleaned.loc[33, "AAPL"]
assert aapl_fill == cleaned.loc[32, "AAPL"]

after_missing = cleaned.isnull().sum()
after_flags = cleaned["AAPL"].lt(lower) | cleaned["AAPL"].gt(upper)
assert cleaned.loc[after_flags, "AAPL"].eq(source.loc[after_flags, "AAPL"]).all()
assert not after_missing.any()
assert not cleaned.duplicated().any()
assert cleaned["frequency"].eq("weekly").all()
assert len(cleaned) == len(source)

csv_path = folder / "cleaned_dataset.csv"
cleaned.to_csv(csv_path, index=False, date_format="%Y-%m-%d")
pd.testing.assert_frame_equal(
    cleaned, pd.read_csv(csv_path, parse_dates=["date"]), check_dtype=False
)

missing_rows = "\n".join(
    f"| {col} | {before_missing[col]} | {after_missing[col]} |"
    for col in cleaned.columns
)
log = f"""# Week 2, Day 4 | Data cleaning

I used the weekly stock index series bundled with [Plotly Express](https://plotly.com/python-api-reference/generated/plotly.express.data.html#plotly.express.data.stocks). The values are relative to the start of each series. I kept GOOG, AAPL and AMZN for 105 weeks. To practise the cleaning methods on real observations, I intentionally introduced four blanks, two label variants, one duplicate row and one AAPL spike. The original data serves as the reference. The cleaned CSV is a training example.

## Before and after

| Check | Before | After |
|---|---:|---:|
| Rows | {len(raw)} | {len(cleaned)} |
| Columns | {raw.shape[1]} | {cleaned.shape[1]} |
| Missing cells | {before_missing.sum()} | {after_missing.sum()} |
| Exact duplicate rows | {before_duplicates} | {cleaned.duplicated().sum()} |
| Noncanonical frequency labels, excluding blanks | {before_bad_labels} | {cleaned["frequency"].ne("weekly").sum()} |
| AAPL values outside the same IQR fences | {outlier_count} | {after_flags.sum()} |

| Column | Missing before | Missing after |
|---|---:|---:|
{missing_rows}

## Cleaning decisions

- Counted nulls with `isnull().sum()`. Removed the exact duplicate, parsed dates, sorted by date and checked that every remaining date was seven days apart.
- Trimmed spaces, normalised case and corrected `wekly` to `weekly`. Filled the missing frequency with its mode because this training dataset has a single known sampling interval.
- Used a mean of {goog_mean:.6f} for the GOOG blank and a median of {amzn_median:.6f} for the AMZN blank to demonstrate both methods. These whole-series statistics are for the exercise and would use future data if applied in a forecasting pipeline.
- Used one-step forward fill for the AAPL blank. It borrowed {aapl_fill:.6f} from the prior week. This assumes the missing week stayed close to the last recorded value.
- Used the 1.5×IQR rule for AAPL. The fences were {lower:.6f} and {upper:.6f}. I confirmed the injected value of 9.0 on {spike_date.date()} against the original series and capped it at the upper fence. The same fences were used for the before-and-after comparison. I kept the other {after_flags.sum()} flagged values after checking that they matched the original observations.
- Reopened the exported CSV and verified that it matched the cleaned DataFrame. Re-run with `python clean_data.py` in an environment with pandas and Plotly.
"""
(folder / "cleaning_log.md").write_text(log, encoding="utf-8")
print(f"Verified {len(cleaned)} rows, {after_missing.sum()} missing cells and {after_flags.sum()} remaining AAPL IQR flags.")
