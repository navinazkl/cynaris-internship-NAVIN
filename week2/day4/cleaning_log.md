# Week 2, Day 4 | Data cleaning

I used the weekly stock index series bundled with [Plotly Express](https://plotly.com/python-api-reference/generated/plotly.express.data.html#plotly.express.data.stocks). The values are relative to the start of each series. I kept GOOG, AAPL and AMZN for 105 weeks. To practise the cleaning methods on real observations, I intentionally introduced four blanks, two label variants, one duplicate row and one AAPL spike. The original data serves as the reference. The cleaned CSV is a training example.

## Before and after

| Check | Before | After |
|---|---:|---:|
| Rows | 106 | 105 |
| Columns | 5 | 5 |
| Missing cells | 4 | 0 |
| Exact duplicate rows | 1 | 0 |
| Noncanonical frequency labels, excluding blanks | 2 | 0 |
| AAPL values outside the same IQR fences | 4 | 3 |

| Column | Missing before | Missing after |
|---|---:|---:|
| date | 0 | 0 |
| GOOG | 1 | 0 |
| AAPL | 1 | 0 |
| AMZN | 1 | 0 |
| frequency | 1 | 0 |

## Cleaning decisions

- Counted nulls with `isnull().sum()`. Removed the exact duplicate, parsed dates, sorted by date and checked that every remaining date was seven days apart.
- Trimmed spaces, normalised case and corrected `wekly` to `weekly`. Filled the missing frequency with its mode because this training dataset has a single known sampling interval.
- Used a mean of 1.046854 for the GOOG blank and a median of 1.421864 for the AMZN blank to demonstrate both methods. These whole-series statistics are for the exercise and would use future data if applied in a forecasting pipeline.
- Used one-step forward fill for the AAPL blank. It borrowed 1.243314 from the prior week. This assumes the missing week stayed close to the last recorded value.
- Used the 1.5×IQR rule for AAPL. The fences were 0.644007 and 1.594121. I confirmed the injected value of 9.0 on 2018-10-08 against the original series and capped it at the upper fence. The same fences were used for the before-and-after comparison. I kept the other 3 flagged values after checking that they matched the original observations.
- Reopened the exported CSV and verified that it matched the cleaned DataFrame. Re-run with `python clean_data.py` in an environment with pandas and Plotly.
