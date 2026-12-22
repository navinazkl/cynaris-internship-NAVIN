(sourceFolder as text) as table =>
let
    Files = Table.SelectRows(Folder.Contents(sourceFolder), each List.Contains({"sales_2026-Q1.csv", "sales_2026-Q2.csv"}, [Name])),
    ReadCsv = (content as binary) as table => Table.PromoteHeaders(Csv.Document(content, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),
    Combined = Table.Combine(List.Transform(Files[Content], ReadCsv)),
    Typed = Table.TransformColumnTypes(Combined, {{"Order ID", Int64.Type}, {"Order Date", type date}, {"Region", type text}, {"Category", type text}, {"Product", type text}, {"Units", Int64.Type}, {"Revenue", Currency.Type}, {"COGS", Currency.Type}}, "en-US"),
    Trimmed = Table.TransformColumns(Typed, {{"Region", Text.Trim, type text}, {"Category", Text.Trim, type text}, {"Product", Text.Trim, type text}}),
    Quarter = Table.AddColumn(Trimmed, "Quarter", each Text.From(Date.Year([Order Date])) & "-Q" & Text.From(Date.QuarterOfYear([Order Date])), type text),
    Profit = Table.AddColumn(Quarter, "Gross Profit", each [Revenue] - [COGS], Currency.Type)
in
    Table.Sort(Profit, {{"Order ID", Order.Ascending}})
