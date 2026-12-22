# Week 3 Day 2 - DAX Basics

These examples use the simulated retail sales from the Week 3 Power BI report. Use one row per order in `Sales`, with `Order Date`, `Region`, `Net Sales` and `COGS`. Use a separate, contiguous, marked `Date` table with a unique date column, an integer Calendar Year column and an active one-to-many relationship from `Date[Date]` to `Sales[Order Date]`. COGS is an illustrative input, available in the Week 3 Day 3 source CSVs.

## 1. Total sales - measure

```dax
Total Sales = SUM ( Sales[Net Sales] )
```

Adds net sales within the current filter context. A North region slicer restricts the total to North orders.

## 2. North sales - measure with CALCULATE

```dax
North Sales =
CALCULATE ( [Total Sales], Sales[Region] = "North" )
```

Sets the region filter on Sales to North while retaining filters such as product and date. A conflicting filter directly on `Sales[Region]` is replaced.

## 3. YTD sales - measure with DATESYTD

```dax
YTD Sales =
CALCULATE ( [Total Sales], DATESYTD ( 'Date'[Date] ) )
```

Expands each calendar-year date context from January 1 through the last visible date. For a June 2026 row, this returns sales from January through the last date in June.

## 4. Running sales - measure with EARLIER

```dax
Running Sales =
SUMX (
    VALUES ( 'Date'[Calendar Year] ),
    VAR Cutoff = CALCULATE ( MAX ( 'Date'[Date] ) )
    RETURN
        CALCULATE (
            [Total Sales],
            FILTER (
                ALL ( 'Date' ),
                'Date'[Calendar Year] = EARLIER ( 'Date'[Calendar Year] )
                    && 'Date'[Date] <= Cutoff
            )
        )
)
```

`SUMX` supplies the outer row context for the year. `FILTER` supplies a second row context, so `EARLIER` can retrieve the outer year. `CALCULATE` turns the current year row into a filter when finding its cutoff. The measure accumulates from January 1 through each visible year's cutoff and keeps product and region filters. Earlier dates in the year are included even if a date slicer starts midyear. A subtotal spanning several years adds their separate running totals.

## 5. Profit margin - calculated column

```dax
Profit Margin % =
DIVIDE ( Sales[Net Sales] - Sales[COGS], Sales[Net Sales] )
```

Computes an order-level percentage at model refresh. Format the column as a percentage. A zero-revenue row returns blank. For grouped reporting, divide the sum of profit by the sum of revenue so large and small orders receive the correct weights.

## Context and checks

Row context identifies the row being evaluated by a calculated column or iterator. Filter context is the set of filters applied by the visual, slicers, relationships or DAX. `CALCULATE` inside a row context converts the current row values into filters and then applies its explicit filter arguments.

Using the supplied 216 orders as the reference, total sales is INR 4,262,623, and the June 2026 YTD and running totals should match that value with no other filters. A North-only view should make Total Sales equal North Sales. For a single order with revenue 100 and COGS 70, the margin column should read 30%.

References: [Microsoft DAX overview](https://learn.microsoft.com/dax/dax-overview), [DATESYTD](https://learn.microsoft.com/dax/datesytd-function-dax), [EARLIER](https://learn.microsoft.com/dax/earlier-function-dax).

