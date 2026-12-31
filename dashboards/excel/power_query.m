// Power Query (Advanced Editor). Change the path.
let
  Source = Csv.Document(File.Contents("C:\project\data\raw\olist_orders_dataset.csv"), [Delimiter=",", Encoding=65001]),
  Head = Table.PromoteHeaders(Source),
  Typed = Table.TransformColumnTypes(Head, {{"order_purchase_timestamp", type datetime}}),
  Kept = Table.SelectRows(Typed, each [order_status] <> "canceled" and [order_status] <> "unavailable")
in Kept
