# Diamond pricing | Executive summary

**Decision.** Use comparable stones to review list prices. Start with carat bands, then compare cut, color and clarity within each band.

The analysis used 53,775 listings after removing 20 rows with nonpositive dimensions or other required measures and 145 exact duplicate rows. Median prices were $788 up to 0.50 ct, $2,528 for 0.51–1.00 ct, and $15,392 above 2.00 ct. Carat and list price had a Spearman correlation of 0.963. A log-price model using carat and grades had an average absolute holdout error of $404, compared with $2,794 for a baseline that used the training median. The price data do not establish demand or achieved sales.

1. **Pricing team:** Use grade-matched comparables and review listings that fall far from the expected range before publishing price changes.
2. **Merchandising team:** Review model errors separately above one carat. The model tended to underpredict several larger bands, so manual comparison is especially useful there.
3. **Analytics team:** Re-run the benchmark on recent inventory and join sold prices and sell-through before using it to set markdowns or buying targets.

The notebook contains the checks and method. The Power BI Desktop draft shows counts and average listed prices, with filters for carat band, cut and color.

Source: [Kaggle Diamonds](https://www.kaggle.com/datasets/shivam2503/diamonds) and the [ggplot2 dataset documentation](https://ggplot2.tidyverse.org/reference/diamonds.html).
