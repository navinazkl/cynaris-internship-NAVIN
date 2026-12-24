# Retail KPI framework

This framework uses simulated retail orders from January through June 2026. The proposed targets are training assumptions. Compare monthly results with monthly targets and review the leading indicators weekly. The dataset supports six KPIs. Four proposed leading indicators require additional data.

| KPI | Type | Formula | Owner | Review | Target | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Net revenue | Lagging | SUM of Net Sales | Retail finance lead | Monthly | ≥ INR 800,000 | Sales |
| Orders | Lagging | COUNT of distinct Order ID | Sales operations lead | Monthly | ≥ 40 | Sales |
| Units sold | Lagging | SUM of Units | Merchandising lead | Monthly | ≥ 200 | Sales |
| Average order value | Lagging | Net revenue ÷ orders | Retail finance lead | Monthly | ≥ INR 20,000 | Sales |
| Month-over-month revenue growth | Lagging | (Current month revenue ÷ prior comparable month revenue − 1) × 100 | Commercial lead | Monthly | ≥ 5% | Sales |
| Furniture revenue share | Lagging | Furniture net revenue ÷ total net revenue × 100 | Category lead | Monthly | ≤ 60% | Sales |
| In-stock rate | Leading | In-stock active SKU-store-days ÷ expected active SKU-store-days × 100 | Inventory lead | Weekly | ≥ 95% | Stock snapshots and active assortment |
| Replenishment on-time rate | Leading | Replenishment orders received by their due date ÷ replenishment orders due × 100 | Supply chain lead | Weekly | ≥ 95% | Purchase orders and receipts |
| Checkout completion rate | Leading | Checkout sessions with an order ÷ eligible sessions that started checkout × 100 | E-commerce lead | Weekly | ≥ 70% | Checkout events |
| Promotion readiness | Leading | Due campaigns with approved pricing, stock and creative before launch ÷ campaigns due to launch × 100 | Marketing operations lead | Weekly | ≥ 90% | Campaign checklist |

Mark a ratio unavailable when its denominator is zero. January has no prior month in the file, so January growth is unavailable. The price basis is the supplied Net Sales field. Category share uses total period revenue for the same region and date selection.

A lagging KPI describes a result that has already occurred. A leading KPI measures conditions a team can act on before a future result, such as shelf availability before the next sales period. In the report, sum the Orders field because the source contains preaggregated monthly groups. Counting sheet rows would count those groups instead of orders.

A measure is a defined calculation, such as SUM of Net Sales. A metric is a tracked value, such as monthly net revenue. It becomes a KPI when it is tied to a business objective, an owner and a target.
