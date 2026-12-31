// Power Query template. Change OlistFolder to your extracted data/raw directory.
let
    OlistFolder = "D:\Ecommerce-Business-Intelligence-and-Customer-Analytics-Platform\data\raw\",
    Source = Csv.Document(
        File.Contents(OlistFolder & "olist_orders_dataset.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"order_id", type text},
            {"customer_id", type text},
            {"order_status", type text},
            {"order_purchase_timestamp", type datetime},
            {"order_delivered_customer_date", type datetime},
            {"order_estimated_delivery_date", type datetime}
        }
    ),
    EligibleOrders = Table.SelectRows(
        ChangedTypes,
        each [order_status] <> "canceled" and [order_status] <> "unavailable"
    )
in
    EligibleOrders
