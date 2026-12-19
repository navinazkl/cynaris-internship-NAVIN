# Retail Sales | Week 3 Day 1

This Power BI project uses 216 simulated retail orders from January to June 2026. The CSV beside the project is the source. The Import model reads an embedded copy through Power Query's Csv.Document so the project can be refreshed on another computer without changing a file path.

| Page | What it shows |
| --- | --- |
| Overview | Monthly net revenue and regional revenue |
| Drill-down | Revenue by category with product as the next level, plus a product detail table |
| KPI Summary | Net revenue, distinct orders, units sold, average order value and regional totals |

Each page has date, region and category slicers. In the drill-down chart, use the visual header's drill controls or choose a category to narrow the detail. Average order value divides net revenue by the distinct order count. Baseline totals are **216 orders**, **1,084 units**, **INR 4,262,623.00** net revenue and **INR 19,734.37** average order value.

Open the entire folder's Retail Sales.pbip in Power BI Desktop and select Refresh to populate the imported model. Use Save As to create a PBIX copy if needed. The overview preview is a separate static rendering of the CSV.

Power BI's base theme is from Microsoft's Fabric CLI sample and is included under the accompanying MIT license.
